"""Motor de lógica modal proposicional sobre fluxos de trabalho.

Leitura de Kripke usada aqui:
  - mundos   = pontos de um caminho pelo fluxo (passo + o que já aconteceu);
  - acesso   = "o próximo passo pode ser";
  - □p em s  = p vale em TODO caminho que chega a s   (análise "must");
  - ◇p em s  = p vale em ALGUM caminho que chega a s  (análise "may");
  - O(p)     = obrigação deôntica: p precisa valer antes de um efeito externo;
  - K(r)     = risco r é conhecido por algum passo que o verifica depois.

Camadas de crença (do mais rígido ao mais solto):
  - DOGMA    invariante deôntico. Nenhum agente relaxa; --forcar não passa.
  - AXIOMA   premissa aceita sem prova, mas com teste marcado. Vale □ desde o início.
  - TEOREMA  o que a auditoria deriva: □p e ◇p em cada passo.
  - HIPÓTESE aposta do estrategista, com kill-switch (fica no texto dos agentes).

Cada regra devolve Achados com a fórmula que falhou, para a auditoria
ser legível e repetível. Só usa a biblioteca padrão.
"""

from __future__ import annotations

import tomllib
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path

from .raciocinio import CRIATIVOS, METODOS

EFEITOS = {"leitura", "escrita", "externo"}
SEVERIDADES = ("alta", "media", "baixa")


@dataclass
class Passo:
    id: str
    agente: str = ""
    descricao: str = ""
    ferramentas: list[str] = field(default_factory=list)
    requer: list[str] = field(default_factory=list)
    produz: list[str] = field(default_factory=list)
    riscos: list[str] = field(default_factory=list)
    verifica: list[str] = field(default_factory=list)
    efeito: str = "leitura"
    offline: bool = False
    proximos: list[str] = field(default_factory=list)
    apos_h: float = 0.0  # só fica pronto X horas depois do passo anterior (ex.: ler métricas 48 h depois)
    comando: list[str] = field(default_factory=list)  # passo determinístico: roda isto em vez do modelo
    metodos: list[str] | None = None
    contexto_extra: list[str] = field(default_factory=list)


@dataclass
class Regra:
    """□(se → entao_antes): quando `se` é produzido, cada item de
    `entao_antes` já precisa valer em todos os caminhos."""

    se: str
    entao_antes: list[str]
    motivo: str = ""


@dataclass
class Dogma(Regra):
    """Mesma forma da Regra, mas inviolável: bloqueia até com --forcar."""

    id: str = ""


@dataclass
class Axioma:
    """Premissa assumida verdadeira desde o início, que algum passo precisa testar."""

    id: str
    afirma: str
    porque: str = ""
    testado_por: str = ""


# Dogmas embutidos: valem para todo fluxo e não podem ser desligados.
DOGMAS_EMBUTIDOS = {
    "R6-deontico": "Nada externo sem aprovação humana garantida.",
    "R6-offline": "Agente sozinho nunca publica, envia nem paga.",
    "R8-laco": "Nenhum laço pode prender um agente para sempre.",
    "R7-dogma": "Dogma declarado no fluxo.",
}


@dataclass
class Fluxo:
    nome: str
    inicio: str
    objetivo: list[str]
    passos: dict[str, Passo]
    regras: list[Regra] = field(default_factory=list)
    origem: str = ""
    axiomas: list[Axioma] = field(default_factory=list)
    dogmas: list[Dogma] = field(default_factory=list)
    adaptativo: bool = False
    limite_contexto: int = 24000
    prioridades: list[str] = field(default_factory=list)

    def premissas(self) -> set[str]:
        return {a.afirma for a in self.axiomas}

    def terminais(self) -> list[str]:
        return [p.id for p in self.passos.values() if not p.proximos]

    def predecessores(self) -> dict[str, list[str]]:
        pred: dict[str, list[str]] = {pid: [] for pid in self.passos}
        for p in self.passos.values():
            for n in p.proximos:
                if n in pred:
                    pred[n].append(p.id)
        return pred


@dataclass
class Achado:
    regra: str
    severidade: str
    passo: str
    formula: str
    explicacao: str
    sugestao: str = ""

    @property
    def dogma(self) -> bool:
        return self.regra in DOGMAS_EMBUTIDOS


def bloqueia(achados: list[Achado], forcar: bool = False) -> list[Achado]:
    """Achados que impedem iniciar. --forcar só passa por cima do que não é dogma."""
    altas = [a for a in achados if a.severidade == "alta"]
    return [a for a in altas if a.dogma] if forcar else altas


class FluxoInvalido(ValueError):
    pass


def carregar(caminho: str | Path) -> Fluxo:
    caminho = Path(caminho)
    with caminho.open("rb") as f:
        dados = tomllib.load(f)
    return de_dict(dados, origem=str(caminho))


def de_dict(dados: dict, origem: str = "") -> Fluxo:
    meta = dados.get("fluxo") or {}
    if "inicio" not in meta:
        raise FluxoInvalido(f"{origem}: falta [fluxo].inicio")
    passos: dict[str, Passo] = {}
    for bruto in dados.get("passo", []):
        desconhecidas = set(bruto) - set(Passo.__dataclass_fields__)
        if desconhecidas:
            raise FluxoInvalido(f"{origem}: passo {bruto.get('id')} tem chaves desconhecidas {sorted(desconhecidas)}")
        p = Passo(**bruto)
        if p.efeito not in EFEITOS:
            raise FluxoInvalido(f"{origem}: passo {p.id} tem efeito '{p.efeito}' (use {sorted(EFEITOS)})")
        if p.id in passos:
            raise FluxoInvalido(f"{origem}: passo {p.id} repetido")
        passos[p.id] = p
    if meta["inicio"] not in passos:
        raise FluxoInvalido(f"{origem}: inicio '{meta['inicio']}' não é um passo")
    for p in passos.values():
        for n in p.proximos:
            if n not in passos:
                raise FluxoInvalido(f"{origem}: passo {p.id} aponta para '{n}', que não existe")
    adaptativo = meta.get("adaptativo", False)
    limite = meta.get("limite_contexto", 24000)
    prioridades = meta.get("prioridades", [])
    if type(adaptativo) is not bool or type(limite) is not int or limite <= 0:
        raise FluxoInvalido(f"{origem}: adaptativo deve ser booleano e limite_contexto inteiro positivo")
    if not isinstance(prioridades, list) or not all(isinstance(x, str) and x.strip() for x in prioridades):
        raise FluxoInvalido(f"{origem}: prioridades deve ser uma lista de textos")
    for p in passos.values():
        m = p.metodos
        if m is not None and (not isinstance(m, list) or len(m) > 2
                              or not all(isinstance(x, str) and x in METODOS for x in m)
                              or len(set(m)) != len(m)):
            raise FluxoInvalido(f"{origem}: {p.id} aceita até dois métodos distintos de {sorted(METODOS)}")
        criativos = CRIATIVOS.keys() & set(m or ())
        if criativos and (len(criativos) > 1 or p.agente in {"humano", "auditor"} or p.comando
                          or p.efeito == "externo" or p.verifica or any(
                              a.get("testado_por") == p.id for a in dados.get("axioma", []))):
            raise FluxoInvalido(f"{origem}: use um único método criativo em passo de elaboração sem verificações ({p.id})")
        if not isinstance(p.contexto_extra, list) or not all(
                isinstance(q, str) and q in passos and q != p.id for q in p.contexto_extra):
            raise FluxoInvalido(f"{origem}: contexto_extra inválido em {p.id}")
        if not adaptativo and (m is not None or p.contexto_extra or prioridades or "limite_contexto" in meta):
            raise FluxoInvalido(f"{origem}: habilite adaptativo = true em [fluxo]")
    regras = [Regra(**r) for r in dados.get("regra", [])]
    dogmas = [Dogma(**d) for d in dados.get("dogma", [])]
    axiomas = [Axioma(**a) for a in dados.get("axioma", [])]
    for a in axiomas:
        if a.testado_por and a.testado_por not in passos:
            raise FluxoInvalido(f"{origem}: axioma {a.id} testado_por '{a.testado_por}', que não existe")
    return Fluxo(
        nome=meta.get("nome", Path(origem).stem if origem else "fluxo"),
        inicio=meta["inicio"],
        objetivo=list(meta.get("objetivo", [])),
        passos=passos,
        regras=regras,
        origem=origem,
        axiomas=axiomas,
        dogmas=dogmas,
        adaptativo=adaptativo, limite_contexto=limite, prioridades=prioridades,
    )


# ---------------------------------------------------------------- semântica


def alcancaveis(fluxo: Fluxo, de: str | None = None, sem: str | None = None) -> set[str]:
    inicio = de or fluxo.inicio
    if inicio == sem:
        return set()
    vistos, pilha = set(), [inicio]
    while pilha:
        atual = pilha.pop()
        if atual in vistos or atual == sem:
            continue
        vistos.add(atual)
        pilha.extend(fluxo.passos[atual].proximos)
    return vistos


def semantica(fluxo: Fluxo) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Ponto fixo do que vale na ENTRADA de cada passo.

    Devolve (necessario, possivel): □ e ◇ por passo. Ciclos convergem
    porque "necessario" só encolhe e "possivel" só cresce.
    """
    vivos = alcancaveis(fluxo)
    universo = set()
    for p in fluxo.passos.values():
        universo |= set(p.produz)
    pred = fluxo.predecessores()
    base = fluxo.premissas()  # axiomas valem □ desde o início
    universo |= base
    nec = {pid: (set(base) if pid == fluxo.inicio else set(universo)) for pid in vivos}
    pos = {pid: set(base) for pid in vivos}
    mudou = True
    while mudou:
        mudou = False
        for pid in vivos:
            if pid == fluxo.inicio:
                continue
            entradas = [q for q in pred[pid] if q in vivos]
            novo_nec = set(universo)
            novo_pos: set[str] = set()
            for q in entradas:
                saida_nec = nec[q] | set(fluxo.passos[q].produz)
                saida_pos = pos[q] | set(fluxo.passos[q].produz)
                novo_nec &= saida_nec
                novo_pos |= saida_pos
            if not entradas:
                novo_nec = set(base)
            if novo_nec != nec[pid] or novo_pos != pos[pid]:
                nec[pid], pos[pid] = novo_nec, novo_pos
                mudou = True
    return nec, pos


def _sccs(fluxo: Fluxo, nos: set[str]) -> list[set[str]]:
    indice, baixo, pilha, na_pilha, saida = {}, {}, [], set(), []
    contador = [0]

    def visitar(v: str) -> None:
        indice[v] = baixo[v] = contador[0]
        contador[0] += 1
        pilha.append(v)
        na_pilha.add(v)
        for w in fluxo.passos[v].proximos:
            if w not in nos:
                continue
            if w not in indice:
                visitar(w)
                baixo[v] = min(baixo[v], baixo[w])
            elif w in na_pilha:
                baixo[v] = min(baixo[v], indice[w])
        if baixo[v] == indice[v]:
            comp = set()
            while True:
                w = pilha.pop()
                na_pilha.discard(w)
                comp.add(w)
                if w == v:
                    break
            saida.append(comp)

    for v in sorted(nos):
        if v not in indice:
            visitar(v)
    return saida


# ---------------------------------------------------------------- auditoria


def caminho_exposto(fluxo: Fluxo, origem: str, risco: str) -> list[str]:
    """Menor caminho sem verificação até um efeito externo, inclusive em ciclos."""
    fila = deque([origem])
    pai = {origem: None}
    while fila:
        atual = fila.popleft()
        p = fluxo.passos[atual]
        if risco in p.verifica:
            continue
        if p.efeito == "externo":
            caminho = []
            while atual is not None:
                caminho.append(atual)
                atual = pai[atual]
            return caminho[::-1]
        for q in p.proximos:
            if q not in pai:
                pai[q] = atual
                fila.append(q)
    return []


def auditar(fluxo: Fluxo) -> list[Achado]:
    achados: list[Achado] = []
    vivos = alcancaveis(fluxo)
    nec, pos = semantica(fluxo)
    terminais = [t for t in fluxo.terminais() if t in vivos]

    def depois(pid: str) -> set[str]:
        alc = set()
        for n in fluxo.passos[pid].proximos:
            alc |= alcancaveis(fluxo, de=n)
        return alc

    # R0 passo inalcançável: ¬◇(estar em s)
    for pid in fluxo.passos:
        if pid not in vivos:
            achados.append(Achado("R0-inalcancavel", "media", pid, f"¬◇{pid}",
                                  "Nenhum caminho a partir do início chega aqui.",
                                  "Ligue o passo a um anterior ou apague-o."))

    for pid in sorted(vivos):
        p = fluxo.passos[pid]
        disponivel_nec = nec[pid]
        disponivel_pos = pos[pid]

        # R1 brecha / R2 impossível
        for req in p.requer:
            if req in disponivel_nec:
                continue
            if req in disponivel_pos:
                achados.append(Achado("R1-brecha", "alta", pid, f"◇¬{req} em {pid}",
                                      f"Existe caminho que chega a '{pid}' sem '{req}'.",
                                      f"Garanta '{req}' em todos os ramos antes de '{pid}' ou ponha um portão."))
            else:
                achados.append(Achado("R2-impossivel", "alta", pid, f"¬◇{req} em {pid}",
                                      f"Nenhum passo anterior produz '{req}'; '{pid}' nunca fica viável.",
                                      f"Crie o passo que produz '{req}' ou retire o requisito."))

        # R5 risco sem vigia: ◇r ∧ ¬K(r)
        vigiado = set()
        for q in depois(pid) | {pid}:
            vigiado |= set(fluxo.passos[q].verifica)
        for r in p.riscos:
            if r not in vigiado:
                achados.append(Achado("R5-ponto-cego", "media", pid, f"◇{r} ∧ ¬K({r})",
                                      f"O risco '{r}' pode acontecer em '{pid}' e nenhum passo seguinte o verifica.",
                                      f"Adicione verifica = [\"{r}\"] num passo posterior (o auditor costuma ser o lugar)."))

        # R6 deôntico: efeito externo exige O(aprovado_humano)
        if p.efeito == "externo":
            if "aprovado_humano" not in disponivel_nec:
                achados.append(Achado("R6-deontico", "alta", pid, "O(aprovado_humano) antes de efeito externo",
                                      f"'{pid}' publica, envia ou paga sem aprovação humana garantida em todo caminho.",
                                      "Ponha antes um passo de portão que produz 'aprovado_humano'."))
            if p.offline:
                achados.append(Achado("R6-offline", "alta", pid, "□(offline → ¬externo)",
                                      f"'{pid}' tem efeito externo e está marcado para rodar com você off.",
                                      "Marque offline = false: a fila para aqui e avisa você."))

    # R3 objetivo: □(fim → g)
    for g in fluxo.objetivo:
        for t in terminais:
            saida = nec[t] | set(fluxo.passos[t].produz)
            if g not in saida:
                sev = "alta" if g not in (pos[t] | set(fluxo.passos[t].produz)) else "media"
                achados.append(Achado("R3-objetivo", sev, t, f"¬□(fim → {g})",
                                      f"O fluxo pode terminar em '{t}' sem atingir '{g}'.",
                                      f"Faça todo ramo que termina passar por quem produz '{g}'."))
    if fluxo.objetivo and not terminais:
        achados.append(Achado("R3-objetivo", "alta", fluxo.inicio, "¬◇fim",
                              "O fluxo não tem passo final alcançável.", "Defina um passo sem 'proximos'."))

    # Regras e dogmas do usuário: □(se → entao_antes)
    for regra in [*fluxo.regras, *fluxo.dogmas]:
        nome_regra = "R7-dogma" if isinstance(regra, Dogma) else "R7-regra"
        for pid in sorted(vivos):
            p = fluxo.passos[pid]
            if regra.se in p.produz:
                for antes in regra.entao_antes:
                    if antes not in nec[pid] and antes not in p.requer:
                        achados.append(Achado(nome_regra, "alta", pid, f"□({regra.se} → {antes})",
                                              f"'{pid}' produz '{regra.se}' sem '{antes}' garantido. {regra.motivo}".strip(),
                                              f"Exija '{antes}' em '{pid}' e garanta-o antes."))
                    elif antes in p.requer and antes not in nec[pid]:
                        pass  # já reportado como R1/R2

    # R8 laço sem saída: ciclo do qual nenhum terminal é alcançável
    for comp in _sccs(fluxo, vivos):
        tem_laco = len(comp) > 1 or any(v in fluxo.passos[v].proximos for v in comp)
        if not tem_laco:
            continue
        alcance = set()
        for v in comp:
            alcance |= alcancaveis(fluxo, de=v)
        if not any(t in alcance for t in terminais):
            nomes = ", ".join(sorted(comp))
            achados.append(Achado("R8-laco", "alta", sorted(comp)[0], f"□◇({nomes}) ∧ ¬◇fim",
                                  f"Laço sem saída entre {nomes}: um agente off rodaria para sempre.",
                                  "Dê ao laço uma saída e um limite de voltas."))

    # R9: um vigia em outro ramo não protege o caminho até o efeito.
    for pid in sorted(vivos):
        for risco in fluxo.passos[pid].riscos:
            caminho = caminho_exposto(fluxo, pid, risco)
            if caminho:
                rota = " → ".join(caminho)
                achados.append(Achado("R9-tardia", "alta", pid, f"◇(externo ∧ ¬K({risco}))",
                                      f"O risco '{risco}' chega sem verificação ao efeito externo: {rota}.",
                                      f"Verifique '{risco}' antes do efeito em todos os ramos."))

    # R11 axioma sem teste: premissa que virou dogma sem ninguém decidir
    for ax in fluxo.axiomas:
        if not ax.testado_por or ax.testado_por not in vivos:
            achados.append(Achado("R11-axioma", "media", fluxo.inicio, f"□{ax.afirma} ∧ ¬◇teste({ax.id})",
                                  f"O axioma {ax.id} ('{ax.afirma}') é assumido e nenhum passo alcançável o testa.",
                                  f"Defina testado_por = \"<passo>\" em {ax.id}, ou promova-o a dogma se for inegociável."))

    # R10 produção morta: p produzido e nunca usado
    usados = set(fluxo.objetivo) | fluxo.premissas()
    for p in fluxo.passos.values():
        usados |= set(p.requer) | set(p.verifica)
    for r in [*fluxo.regras, *fluxo.dogmas]:
        usados |= set(r.entao_antes) | {r.se}
    for pid in sorted(vivos):
        for prod in fluxo.passos[pid].produz:
            if prod not in usados:
                achados.append(Achado("R10-desperdicio", "baixa", pid, f"{prod} ∧ ¬◇uso({prod})",
                                      f"'{prod}' é produzido e ninguém usa.",
                                      "Use, transforme em objetivo ou pare de produzir."))

    ordem = {s: i for i, s in enumerate(SEVERIDADES)}
    achados.sort(key=lambda a: (ordem[a.severidade], a.regra, a.passo))
    return achados


def raio_de_queda(fluxo: Fluxo, proposicao: str) -> list[str]:
    """Passos que deixam de ter base se `proposicao` cair (modus tollens em cadeia)."""
    caidas, passos = {proposicao}, []
    mudou = True
    while mudou:
        mudou = False
        for p in fluxo.passos.values():
            if p.id not in passos and set(p.requer) & caidas:
                passos.append(p.id)
                caidas |= set(p.produz)
                mudou = True
    return passos


def relatorio_md(fluxo: Fluxo, achados: list[Achado]) -> str:
    nec, pos = semantica(fluxo)
    contagem = {s: sum(a.severidade == s for a in achados) for s in SEVERIDADES}
    linhas = [f"# Auditoria modal: {fluxo.nome}", ""]
    if fluxo.origem:
        linhas += [f"Arquivo: `{fluxo.origem}`", ""]
    linhas += [f"Achados: {contagem['alta']} alta · {contagem['media']} média · {contagem['baixa']} baixa", ""]
    if not achados:
        linhas += ["Nenhuma brecha encontrada pelas regras R0–R13.", ""]
    else:
        linhas += ["| Sev. | Regra | Passo | Fórmula que falha | O que significa | Correção |", "|---|---|---|---|---|---|"]
        for a in achados:
            linhas.append(f"| {a.severidade} | {a.regra} | `{a.passo}` | `{a.formula}` | {a.explicacao} | {a.sugestao} |")
        linhas.append("")
    if fluxo.dogmas or fluxo.axiomas:
        linhas += ["## Crenças declaradas", "", "| Tipo | Id | Proposição | Teste / motivo | Se cair, caem |", "|---|---|---|---|---|"]
        for d in fluxo.dogmas:
            linhas.append(f"| dogma | {d.id} | `□({d.se} → {' ∧ '.join(d.entao_antes)})` | {d.motivo} | — (inviolável) |")
        for ax in fluxo.axiomas:
            queda = ", ".join(f"`{x}`" for x in raio_de_queda(fluxo, ax.afirma)) or "—"
            teste = f"testado em `{ax.testado_por}`" if ax.testado_por else "**sem teste**"
            linhas.append(f"| axioma | {ax.id} | `{ax.afirma}` | {teste}. {ax.porque} | {queda} |")
        linhas.append("")
    linhas += ["## O que vale na entrada de cada passo", "", "| Passo | □ garantido | ◇ só em algum caminho |", "|---|---|---|"]
    for pid in fluxo.passos:
        if pid in nec:
            so_pos = sorted(pos[pid] - nec[pid])
            linhas.append(f"| `{pid}` | {', '.join(sorted(nec[pid])) or '—'} | {', '.join(so_pos) or '—'} |")
    linhas.append("")
    return "\n".join(linhas)
