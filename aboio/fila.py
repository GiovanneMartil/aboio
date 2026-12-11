"""Vigia: executa fluxos passo a passo, guarda estado em disco, retoma o que
ficou parado e avisa você quando precisa de decisão humana.

Inspirado no sleepy-agent (Shadow-Alex): o agente não fica "acordado"
gastando token. A fila é retomada por um agendador (Agendador de Tarefas do
Windows) e cada passo só roda quando seus requisitos estão em disco.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
from datetime import datetime, timedelta
from pathlib import Path

from . import aviso, inducao, modal, raciocinio

RAIZ = Path(__file__).resolve().parent.parent
AGENTES = RAIZ / "agentes"
LIMITE_CONTEXTO = 12_000  # caracteres de cada saída anterior levados ao prompt
LOCK_VELHO = timedelta(hours=3)

PENDENTE, PRONTO, RODANDO, FEITO, FALHOU, HUMANO, PULADO = (
    "pendente", "pronto", "rodando", "feito", "falhou", "aguardando_humano", "pulado")


def agora() -> datetime:
    return datetime.now()


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


class ContextoIncompleto(ValueError):
    """Faltam dados para entregar as fontes inteiras ao modelo."""


class Execucao:
    def __init__(self, pasta: Path):
        self.pasta = pasta
        self.arquivo = pasta / "estado.json"
        self.dados = json.loads(self.arquivo.read_text(encoding="utf-8"))
        self.fluxo = modal.de_dict(self.dados["fluxo_bruto"], origem=self.dados["origem"])

    # ---------------------------------------------------------- persistência
    @classmethod
    def criar(cls, base: Path, caminho_fluxo: Path, tema: str) -> "Execucao":
        with caminho_fluxo.open("rb") as f:
            import tomllib
            bruto = tomllib.load(f)
        fluxo = modal.de_dict(bruto, origem=str(caminho_fluxo))
        ident = f"{agora():%Y%m%d-%H%M%S}-{fluxo.nome}"
        pasta, n = base / ident, 1
        while pasta.exists():  # duas execuções no mesmo segundo
            n += 1
            pasta = base / f"{ident}-{n}"
        ident = pasta.name
        (pasta / "saidas").mkdir(parents=True)
        (pasta / "prompts").mkdir()
        dados = {
            "id": ident,
            "origem": str(caminho_fluxo),
            "tema": tema,
            "criado": _iso(agora()),
            "fluxo_bruto": bruto,
            "fatos": sorted(fluxo.premissas()),
            "axiomas_refutados": [],
            "passos": {pid: {"status": PENDENTE, "tentativas": 0} for pid in fluxo.passos},
            "historico": [],
        }
        (pasta / "estado.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
        exe = cls(pasta)
        exe.registrar("criada", fluxo.inicio, f"tema: {tema}")
        return exe

    def salvar(self) -> None:
        tmp = self.arquivo.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.dados, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.arquivo)

    def registrar(self, evento: str, passo: str, nota: str = "") -> None:
        self.dados["historico"].append({"ts": _iso(agora()), "evento": evento, "passo": passo, "nota": nota})
        self.salvar()

    # ---------------------------------------------------------- estado
    def status(self, pid: str) -> str:
        return self.dados["passos"][pid]["status"]

    def marcar(self, pid: str, status: str, **extra) -> None:
        self.dados["passos"][pid].update(status=status, **extra)
        self.registrar(status, pid, extra.get("nota", ""))

    def concluir(self, pid: str, saida: str) -> None:
        passo = self.fluxo.passos[pid]
        (self.pasta / "saidas" / f"{pid}.md").write_text(saida, encoding="utf-8")
        for p in passo.produz:
            if p not in self.dados["fatos"]:
                self.dados["fatos"].append(p)
        self.marcar(pid, FEITO, fim=_iso(agora()))

    def aberta(self) -> bool:
        return any(v["status"] in (PENDENTE, RODANDO, HUMANO) for v in self.dados["passos"].values())

    def prontos(self) -> list[str]:
        """Passos cujos requisitos estão em disco e cujo antecessor terminou."""
        if self.dados.get("axiomas_refutados") or any(
                v["status"] == HUMANO and v.get("nota", "").upper().startswith("BLOQUEIO:")
                for v in self.dados["passos"].values()):
            return []
        pred = self.fluxo.predecessores()
        fatos = set(self.dados["fatos"])
        saida = []
        for pid, passo in self.fluxo.passos.items():
            st = self.status(pid)
            if st not in (PENDENTE, HUMANO):
                continue
            antes = [q for q in pred[pid] if self.status(q) == FEITO]
            if pid != self.fluxo.inicio and not antes:
                continue
            if not set(passo.requer) <= fatos:
                continue
            if passo.apos_h and antes:
                ultimo = max(datetime.fromisoformat(self.dados["passos"][q]["fim"]) for q in antes)
                if agora() < ultimo + timedelta(hours=passo.apos_h):
                    continue
            escolha = self._escolha_de(antes)
            if escolha is not None and pid not in escolha:
                continue
            saida.append(pid)
        return saida

    def _escolha_de(self, antes: list[str]) -> set[str] | None:
        """Se um antecessor escreveu `PROXIMO: x`, só x segue."""
        escolhidos: set[str] = set()
        for q in antes:
            arq = self.pasta / "saidas" / f"{q}.md"
            if not arq.exists():
                continue
            for linha in arq.read_text(encoding="utf-8").splitlines():
                if linha.strip().upper().startswith("PROXIMO:"):
                    escolhidos |= {x.strip() for x in linha.split(":", 1)[1].split(",") if x.strip()}
        return escolhidos or None

    def pular_orfaos(self) -> None:
        """Sem nada pronto nem rodando: o que sobrou pendente nunca vai rodar."""
        if any(self.status(p) in (RODANDO, HUMANO) for p in self.fluxo.passos):
            return
        if self.prontos():
            return
        for pid in self.fluxo.passos:
            if self.status(pid) == PENDENTE and not self.fluxo.passos[pid].apos_h:
                self.marcar(pid, PULADO, nota="nenhum caminho chegou aqui")

    # ---------------------------------------------------------- prompt
    def contexto(self, pid: str) -> dict[str, str]:
        """Em modo adaptativo preserva fontes inteiras ou pede intervenção."""
        fluxo = self.fluxo
        ids = raciocinio.fontes(fluxo, pid) if fluxo.adaptativo else fluxo.passos
        fontes = {}
        restante = fluxo.limite_contexto
        for q in ids:
            if self.status(q) != FEITO:
                if q in fluxo.passos[pid].contexto_extra:
                    raise ContextoIncompleto(f"fonte adicional '{q}' ainda não concluída")
                continue
            arq = self.pasta / "saidas" / f"{q}.md"
            if not arq.is_file():
                if fluxo.adaptativo:
                    raise ContextoIncompleto(f"saída ausente de '{q}'")
                continue
            with arq.open(encoding="utf-8") as f:
                texto = f.read(restante + 1 if fluxo.adaptativo else LIMITE_CONTEXTO)
            if fluxo.adaptativo:
                restante -= len(texto)
                if restante < 0:
                    raise ContextoIncompleto(f"'{q}' excede o limite conjunto de {fluxo.limite_contexto} "
                                            "caracteres. Reduza as entradas ou ajuste o limite em novo fluxo.")
            fontes[q] = texto
        return fontes

    def montar_prompt(self, pid: str) -> str:
        passo = self.fluxo.passos[pid]
        partes = []
        for nome in ("_base", passo.agente):
            # agentes/local/ (fora do git) guarda skills e regras privadas da sua casa
            for arq in (AGENTES / f"{nome}.md", AGENTES / "local" / f"{nome}.md"):
                if arq.exists():
                    partes.append(arq.read_text(encoding="utf-8"))
        partes.append(f"# Execução {self.dados['id']}\n\nTema: {self.dados['tema']}\nFluxo: {self.fluxo.nome}\n")
        garantidos = self.dados["fatos"]
        if self.fluxo.adaptativo:
            garantidos = [x for x in garantidos if x not in self.fluxo.premissas()]
        partes.append(f"# Seu passo: {pid}\n\n{passo.descricao}\n\n"
                      f"Ferramentas e skills indicadas: {', '.join(passo.ferramentas) or '—'}\n"
                      f"Fatos já garantidos: {', '.join(garantidos) or '—'}\n"
                      f"Você precisa entregar: {', '.join(passo.produz) or '—'}\n")
        if passo.verifica:
            partes.append("Verifique cada risco abaixo e responda uma linha `RISCO <nome>: OK` ou "
                          "`RISCO <nome>: FALHA <motivo>`. Qualquer FALHA vira `BLOQUEIO:`.\n- "
                          + "\n- ".join(passo.verifica))
        if passo.riscos:
            partes.append("Riscos conhecidos deste passo (diga se algum se confirmou): " + ", ".join(passo.riscos))
        orientacao = raciocinio.orientacao(self.fluxo, pid)
        if orientacao:
            partes.append(orientacao)
        for q, texto in self.contexto(pid).items():
            partes.append(f"## Saída de `{q}`\n\n{texto}")
        if len(passo.proximos) > 1:
            partes.append("Se só um caminho deve seguir, escreva na última linha `PROXIMO: <id>` "
                          f"(opções: {', '.join(passo.proximos)}).")
        crencas = []
        for d in self.fluxo.dogmas:
            crencas.append(f"- DOGMA {d.id}: □({d.se} → {' ∧ '.join(d.entao_antes)}). {d.motivo} Inviolável.")
        for ax in self.fluxo.axiomas:
            crencas.append(f"- AXIOMA {ax.id}: assumimos `{ax.afirma}`. {ax.porque}")
        if crencas:
            partes.append("# Crenças em vigor\n\nDogmas você não questiona nem contorna. Axiomas você usa, "
                          "mas aponta se a evidência os contradiz.\n\n" + "\n".join(crencas))
        testar = [ax for ax in self.fluxo.axiomas if ax.testado_por == pid]
        if testar:
            partes.append("Teste cada axioma abaixo contra a evidência deste passo e responda uma linha "
                          "`AXIOMA <id>: MANTIDO` ou `AXIOMA <id>: REFUTADO <evidência>`.\n- "
                          + "\n- ".join(f"{ax.id}: {ax.afirma}" for ax in testar))
        partes.append("Se algo impede continuar com segurança, escreva uma linha `BLOQUEIO: <motivo>` e pare.")
        return "\n\n---\n\n".join(partes)


# ---------------------------------------------------------------- execução


def _lock(base: Path):
    arq = base / ".lock"
    if arq.exists():
        idade = agora() - datetime.fromtimestamp(arq.stat().st_mtime)
        if idade < LOCK_VELHO:
            return None
    arq.write_text(str(os.getpid()), encoding="utf-8")
    return arq


def _avaliar(exe: Execucao, pid: str, saida: str, ensaio: bool) -> str:
    """Usa o mesmo veredito para a fila e a memória. Ausência não é sucesso."""
    if ensaio:
        return ""
    passo = exe.fluxo.passos[pid]
    eventos = inducao.extrair(saida, passo, exe.fluxo, exe.dados["id"], _iso(agora()))
    motivos = [l.split(":", 1)[1].strip() for l in saida.splitlines()
               if l.strip().upper().startswith("BLOQUEIO:")]
    # Uma objeção fora da atribuição merece revisão, mas não vira caso estatístico.
    testaveis = {a.id.casefold() for a in exe.fluxo.axiomas if a.testado_por == pid}
    verificaveis = {r.casefold() for r in passo.verifica}
    for linha in saida.splitlines():
        alerta = re.match(r"(AXIOMA|RISCO)\s+([^:\s]+)\s*:\s*(REFUTADO|FALHA)\b",
                          linha.strip().lstrip("-*• "), re.I)
        if alerta:
            tipo, alvo, veredito = alerta.groups()
            permitidos = testaveis if tipo.upper() == "AXIOMA" else verificaveis
            if alvo.casefold() not in permitidos:
                motivos.append(f"{tipo} {alvo}: {veredito} fora do contrato de {pid}")
    unicos = {}
    for e in eventos:
        chave = (e["tipo"], e.get("id", e["chave"]))
        if chave in unicos:
            motivos.append(f"veredito repetido para {chave[1]}")
            if e["resultado"] in inducao.SUCESSO:
                continue
        unicos[chave] = e
    inducao.registrar(exe.pasta.parent, list(unicos.values()))
    for e in unicos.values():
        if e["resultado"] == "falha":
            motivos.append(f"RISCO {e['chave']}: FALHA {e['evidencia']}".strip())
        elif e["resultado"] == "refutado":
            if e["id"] not in exe.dados["axiomas_refutados"]:
                exe.dados["axiomas_refutados"].append(e["id"])
            if e["chave"] in exe.dados["fatos"]:
                exe.dados["fatos"].remove(e["chave"])
            queda = sorted(modal.raio_de_queda(exe.fluxo, e["chave"]))
            motivos.append(f"axioma refutado ({e['id']}). Caem: {', '.join(queda) or 'nada'}")
    if exe.fluxo.adaptativo:
        esperados = [("risco", r) for r in passo.verifica]
        esperados += [("axioma", a.id) for a in exe.fluxo.axiomas if a.testado_por == pid]
        faltam = [nome for tipo, nome in esperados if (tipo, nome) not in unicos]
        if faltam:
            motivos.append(f"sem veredito válido: {', '.join(faltam)}")
    if not motivos:
        return ""
    return "BLOQUEIO: " + " · ".join(motivos)


def _rodar_runner(cfg: dict, prompt_arq: Path, comando_passo: list[str] | None = None) -> tuple[bool, str]:
    comando = comando_passo or cfg.get("comando") or []
    if not comando:
        return True, ("(modo ensaio: nenhum runner configurado em aboio.toml)\n\n"
                      f"Prompt montado em {prompt_arq}")
    prompt = prompt_arq.read_text(encoding="utf-8")
    args = [a.replace("{prompt_arquivo}", str(prompt_arq)) for a in comando]
    usa_stdin = not comando_passo and cfg.get("entrada", "stdin") == "stdin"
    try:
        r = subprocess.run(args, input=prompt if usa_stdin else None, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=cfg.get("timeout_s", 1800), cwd=RAIZ)
    except (OSError, subprocess.TimeoutExpired) as erro:
        return False, f"runner falhou: {erro}"
    if r.returncode != 0:
        return False, f"runner saiu com {r.returncode}\n{r.stderr[-4000:]}"
    return True, r.stdout


def retomar(base: Path, cfg: dict, off: bool, ident: str | None = None, max_passos: int = 50) -> dict:
    """Roda o que estiver pronto. Com off=True só roda passos offline = true."""
    base.mkdir(parents=True, exist_ok=True)
    lock = _lock(base)
    if lock is None:
        return {"ocupado": True}
    resumo = {"feitos": [], "humano": [], "falhas": [], "bloqueios": []}
    try:
        pastas = [base / ident] if ident else sorted(p for p in base.iterdir() if (p / "estado.json").exists())
        for pasta in pastas:
            exe = Execucao(pasta)
            rodados = 0
            while exe.aberta() and rodados < max_passos:
                prontos = exe.prontos()
                if not prontos:
                    exe.pular_orfaos()
                    break
                andou = False
                for pid in prontos:
                    passo = exe.fluxo.passos[pid]
                    precisa_voce = passo.agente == "humano" or (off and not passo.offline)
                    if precisa_voce:
                        if exe.status(pid) != HUMANO:
                            exe.marcar(pid, HUMANO, nota="esperando você")
                            resumo["humano"].append(f"{exe.dados['id']}/{pid}")
                        continue
                    passo_cfg = cfg.get("runner", {})
                    info = exe.dados["passos"][pid]
                    info["tentativas"] += 1
                    exe.marcar(pid, RODANDO, inicio=_iso(agora()))
                    prompt_arq = exe.pasta / "prompts" / f"{pid}.md"
                    try:
                        prompt = exe.montar_prompt(pid)
                    except ContextoIncompleto as erro:
                        ok, saida = False, f"BLOQUEIO: {erro}"
                        bloqueio = saida
                    else:
                        prompt_arq.write_text(prompt, encoding="utf-8")
                        info["caracteres_prompt"] = len(prompt)
                        info["metodos"] = list(raciocinio.metodos(exe.fluxo, pid))
                        ok, saida = _rodar_runner(passo_cfg, prompt_arq, passo.comando)
                        ensaio = not (passo.comando or passo_cfg.get("comando"))
                        bloqueio = _avaliar(exe, pid, saida, ensaio) if ok else ""
                    if ok and not bloqueio and raciocinio.explorar(exe.fluxo, pid):
                        try:
                            saida, ideia = raciocinio.separar_ideia(saida)
                        except ValueError as erro:
                            bloqueio = f"BLOQUEIO: {erro}"
                        else:
                            info["ideia"] = ideia
                    if ok and not bloqueio:
                        exe.concluir(pid, saida)
                        resumo["feitos"].append(f"{exe.dados['id']}/{pid}")
                        andou = True
                    elif bloqueio:
                        (exe.pasta / "saidas" / f"{pid}.md").write_text(saida, encoding="utf-8")
                        exe.marcar(pid, HUMANO, nota=bloqueio.strip())
                        resumo["bloqueios"].append(f"{exe.dados['id']}/{pid}: {bloqueio.strip()}")
                        break  # o restante de prontos foi calculado antes do bloqueio
                    elif info["tentativas"] < passo_cfg.get("tentativas", 2):
                        exe.marcar(pid, PENDENTE, nota=saida[-300:])
                        time.sleep(passo_cfg.get("espera_s", 5))
                        andou = True
                    else:
                        exe.marcar(pid, FALHOU, nota=saida[-300:])
                        resumo["falhas"].append(f"{exe.dados['id']}/{pid}")
                    rodados += 1
                if not andou:
                    break
    finally:
        lock.unlink(missing_ok=True)
    _avisar_resumo(base, cfg, resumo)
    return resumo


def _avisar_resumo(base: Path, cfg: dict, r: dict) -> None:
    if not (r["humano"] or r["falhas"] or r["bloqueios"] or r["feitos"]):
        return
    partes = []
    if r["feitos"]:
        partes.append(f"{len(r['feitos'])} passo(s) feito(s)")
    if r["humano"]:
        partes.append("esperando você: " + ", ".join(r["humano"]))
    if r["bloqueios"]:
        partes.append("bloqueado: " + "; ".join(r["bloqueios"]))
    if r["falhas"]:
        partes.append("falhou: " + ", ".join(r["falhas"]))
    titulo = "aboio: precisa de você" if (r["humano"] or r["bloqueios"] or r["falhas"]) else "aboio: avançou"
    aviso.avisar(cfg.get("aviso", {}), titulo, " · ".join(partes), log=base / "avisos.log")


def aprovar(base: Path, ident: str, pid: str, nota: str = "") -> Execucao:
    exe = Execucao(base / ident)
    if pid not in exe.fluxo.passos:
        raise KeyError(f"passo {pid} não existe em {ident}")
    if exe.status(pid) == FEITO:
        return exe
    if exe.fluxo.passos[pid].agente != "humano" or exe.status(pid) != HUMANO or pid not in exe.prontos():
        raise ValueError("Só é possível aprovar um portão humano pronto e à espera de decisão.")
    texto = f"Aprovado por você em {_iso(agora())}.\n\n{nota}".strip()
    exe.concluir(pid, texto)
    return exe


def reabrir(base: Path, ident: str, pid: str) -> Execucao:
    """Volta um passo bloqueado ou falho para a fila (o agente roda de novo)."""
    exe = Execucao(base / ident)
    if pid not in exe.fluxo.passos:
        raise KeyError(f"passo {pid} não existe em {ident}")
    if exe.dados.get("axiomas_refutados"):
        raise ValueError("Axioma refutado. Revise a premissa e inicie uma nova execução.")
    exe.dados["passos"][pid]["tentativas"] = 0
    exe.marcar(pid, PENDENTE, nota="reaberto por você")
    return exe


def listar(base: Path) -> list[dict]:
    if not base.exists():
        return []
    linhas = []
    for pasta in sorted(base.iterdir()):
        if not (pasta / "estado.json").exists():
            continue
        exe = Execucao(pasta)
        cont: dict[str, int] = {}
        for v in exe.dados["passos"].values():
            cont[v["status"]] = cont.get(v["status"], 0) + 1
        esperando = [p for p, v in exe.dados["passos"].items() if v["status"] == HUMANO]
        ideias = {p: v["ideia"] for p, v in exe.dados["passos"].items() if v["status"] == FEITO and v.get("ideia")}
        linhas.append({"ideias": ideias, "id": exe.dados["id"], "tema": exe.dados["tema"], "contagem": cont, "esperando": esperando})
    return linhas
