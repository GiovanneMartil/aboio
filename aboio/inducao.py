"""Memória indutiva: o que as execuções passadas dizem sobre axiomas e riscos.

Dedução diz o que SEGUE das premissas. Indução diz o quanto confiar nelas,
a partir de casos repetidos. Cada vez que um agente responde
`AXIOMA A1: MANTIDO|REFUTADO` ou `RISCO r: OK|FALHA`, a fila grava um evento
em estado/memoria.jsonl. Daqui sai:

  confiança = (Σ w·sucesso + 1) / (Σ w + 2)
  (regra de sucessão de Laplace, com peso w = 0,5^(idade/meia-vida))

O peso faz o passado recente valer mais: um axioma que era verdade há um ano
e falhou nas últimas semanas perde confiança rápido.

A indução NUNCA promove nada a dogma sozinha. Dogma depende do custo do erro,
não da frequência do acerto (ver docs/pensamento.md).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from . import modal

ARQUIVO = "memoria.jsonl"
MEIA_VIDA_DIAS = 60.0
MINIMO_CASOS = 3

SUCESSO = {"mantido", "ok"}
FALHA = {"refutado", "falha"}


@dataclass
class Estatistica:
    tipo: str          # axioma | risco
    chave: str         # a proposição (axioma) ou o nome do risco
    casos: int
    sucessos: int
    falhas: int
    confianca: float   # P(axioma vale) ou P(risco não acontece)
    sequencia: int     # +n sucessos seguidos no fim, -n falhas seguidas
    ultimo: str

    @property
    def veredito(self) -> str:
        if self.casos < MINIMO_CASOS:
            return "pouca evidência"
        if self.tipo == "axioma":
            if self.confianca < 0.35:
                return "frágil"
            if self.confianca >= 0.85 and self.sequencia >= MINIMO_CASOS:
                return "consolidado"
            return "instável"
        if self.confianca < 0.6:
            return "recorrente"
        return "controlado"


# ---------------------------------------------------------------- disco


def registrar(base: Path, eventos: list[dict]) -> None:
    if not eventos:
        return
    base.mkdir(parents=True, exist_ok=True)
    with (base / ARQUIVO).open("a", encoding="utf-8") as f:
        for e in eventos:
            f.write(json.dumps(e, ensure_ascii=False) + "\n")


def carregar(base: Path) -> list[dict]:
    arq = base / ARQUIVO
    if not arq.exists():
        return []
    eventos = []
    for linha in arq.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha:
            try:
                eventos.append(json.loads(linha))
            except json.JSONDecodeError:
                continue  # linha corrompida não derruba a memória
    return eventos


def extrair(saida: str, passo: modal.Passo, fluxo: modal.Fluxo, execucao: str, ts: str) -> list[dict]:
    """Lê as linhas AXIOMA/RISCO da saída de um agente e vira eventos."""
    axiomas = {ax.id.upper(): ax for ax in fluxo.axiomas if ax.testado_por == passo.id}
    riscos = {r.lower(): r for r in passo.verifica}
    eventos = []
    for linha in saida.splitlines():
        t = linha.strip().lstrip("-*• ").strip()
        cabeca, _, resto = t.partition(":")
        partes = cabeca.split()
        if len(partes) != 2 or not resto.strip():
            continue
        tipo, nome = partes[0].upper(), partes[1]
        palavra, _, evidencia = resto.strip().partition(" ")
        resultado = palavra.strip(".,;").lower()
        if resultado not in {"AXIOMA": {"mantido", "refutado"}, "RISCO": {"ok", "falha"}}.get(tipo, ()):
            continue
        if tipo == "AXIOMA" and nome.upper() in axiomas:
            ax = axiomas[nome.upper()]
            eventos.append({"ts": ts, "tipo": "axioma", "chave": ax.afirma, "id": ax.id, "fluxo": fluxo.nome,
                            "execucao": execucao, "passo": passo.id, "resultado": resultado,
                            "evidencia": evidencia.strip()[:300]})
        elif tipo == "RISCO" and nome.lower() in riscos:
            eventos.append({"ts": ts, "tipo": "risco", "chave": riscos[nome.lower()], "fluxo": fluxo.nome,
                            "execucao": execucao, "passo": passo.id, "resultado": resultado,
                            "evidencia": evidencia.strip()[:300]})
    return eventos


# ---------------------------------------------------------------- indução


def resumir(eventos: list[dict], agora: datetime | None = None,
            meia_vida_dias: float = MEIA_VIDA_DIAS) -> dict[tuple[str, str], Estatistica]:
    agora = agora or datetime.now()
    grupos: dict[tuple[str, str], list[dict]] = {}
    for e in eventos:
        grupos.setdefault((e["tipo"], e["chave"]), []).append(e)
    saida = {}
    for (tipo, chave), lista in grupos.items():
        lista.sort(key=lambda e: e["ts"])
        peso_total = peso_sucesso = 0.0
        for e in lista:
            idade = max((agora - datetime.fromisoformat(e["ts"])).total_seconds() / 86400, 0.0)
            w = 0.5 ** (idade / meia_vida_dias)
            peso_total += w
            if e["resultado"] in SUCESSO:
                peso_sucesso += w
        sequencia = 0
        for e in reversed(lista):
            ok = e["resultado"] in SUCESSO
            if sequencia == 0:
                sequencia = 1 if ok else -1
            elif (sequencia > 0) == ok:
                sequencia += 1 if ok else -1
            else:
                break
        sucessos = sum(e["resultado"] in SUCESSO for e in lista)
        saida[(tipo, chave)] = Estatistica(
            tipo=tipo, chave=chave, casos=len(lista), sucessos=sucessos, falhas=len(lista) - sucessos,
            confianca=(peso_sucesso + 1) / (peso_total + 2), sequencia=sequencia, ultimo=lista[-1]["ts"])
    return saida


def achados(fluxo: modal.Fluxo, memoria: dict[tuple[str, str], Estatistica]) -> list[modal.Achado]:
    """R12 (axioma frágil ou consolidado) e R13 (risco recorrente)."""
    out = []
    for ax in fluxo.axiomas:
        est = memoria.get(("axioma", ax.afirma))
        if not est:
            continue
        v = est.veredito
        alvo = ax.testado_por or fluxo.inicio
        if v == "frágil":
            out.append(modal.Achado(
                "R12-inducao", "media", alvo, f"P({ax.afirma}) ≈ {est.confianca:.2f} em {est.casos} casos",
                f"O axioma {ax.id} foi refutado {est.falhas} de {est.casos} vezes: a premissa provavelmente é falsa.",
                f"Rebaixe {ax.id} a hipótese do estrategista ou troque por outra premissa testável."))
        elif v == "consolidado":
            out.append(modal.Achado(
                "R12-inducao", "baixa", alvo, f"P({ax.afirma}) ≈ {est.confianca:.2f}, {est.sequencia} seguidos",
                f"O axioma {ax.id} se manteve {est.sucessos} de {est.casos} vezes.",
                "Pode ser testado com menos frequência. Só promova a dogma se errar for irreversível."))
    for p in fluxo.passos.values():
        for r in p.riscos:
            est = memoria.get(("risco", r))
            if est and est.veredito == "recorrente":
                out.append(modal.Achado(
                    "R13-recorrente", "media", p.id, f"P({r}) ≈ {1 - est.confianca:.2f} em {est.casos} casos",
                    f"O risco '{r}' se confirmou {est.falhas} de {est.casos} vezes: não é exceção, é padrão.",
                    f"Ataque a causa em '{p.id}' (instrução, ferramenta ou regra) em vez de só verificar depois."))
    return out


def secao_md(fluxo: modal.Fluxo, memoria: dict[tuple[str, str], Estatistica]) -> str:
    linhas = ["## Memória indutiva", ""]
    if not fluxo.axiomas and not any(p.riscos for p in fluxo.passos.values()):
        return ""
    if fluxo.axiomas:
        linhas += ["Prioridade de teste = tamanho do raio de queda × (1 − confiança): onde o erro custa mais e é mais provável.", "",
                   "| Axioma | Proposição | Casos | Mantido / refutado | Confiança | Sequência | Raio | Prioridade | Veredito |",
                   "|---|---|---|---|---|---|---|---|---|"]
        linhas_ax = []
        for ax in fluxo.axiomas:
            est = memoria.get(("axioma", ax.afirma))
            raio = len(modal.raio_de_queda(fluxo, ax.afirma))
            conf = est.confianca if est else 0.5
            prioridade = raio * (1 - conf)
            if est:
                seq = f"+{est.sequencia}" if est.sequencia > 0 else str(est.sequencia)
                linhas_ax.append((prioridade, f"| {ax.id} | `{ax.afirma}` | {est.casos} | {est.sucessos} / {est.falhas} | "
                                              f"{conf:.2f} | {seq} | {raio} | {prioridade:.1f} | {est.veredito} |"))
            else:
                linhas_ax.append((prioridade, f"| {ax.id} | `{ax.afirma}` | 0 | — | 0.50 (sem dados) | — | {raio} | "
                                              f"{prioridade:.1f} | sem evidência |"))
        linhas += [l for _, l in sorted(linhas_ax, key=lambda x: -x[0])] + [""]
    riscos = sorted({r for p in fluxo.passos.values() for r in p.riscos})
    com_dados = [memoria[("risco", r)] for r in riscos if ("risco", r) in memoria]
    if com_dados:
        linhas += ["| Risco | Casos | OK / falha | P(acontecer) | Veredito |", "|---|---|---|---|---|"]
        for est in sorted(com_dados, key=lambda e: e.confianca):
            linhas.append(f"| `{est.chave}` | {est.casos} | {est.sucessos} / {est.falhas} | {1 - est.confianca:.2f} | {est.veredito} |")
        linhas.append("")
    return "\n".join(linhas)
