"""Escolha local de métodos e fontes. Não chama modelos nem promove hipóteses a fatos."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .modal import Fluxo

CRIATIVOS = {
    "contrainducao": "Mesmo se a tese funciona, conteste sua explicação ou sua métrica. O que ela torna invisível?",
    "analogia": "Importe de outro domínio um mecanismo que resolva restrição parecida. Aponte onde a analogia falha.",
    "inversao": "Inverta uma convenção dispensável do problema e derive uma alternativa executável.",
}

METODOS = {
    **CRIATIVOS,
    "comportamental": "Separe conduta observada de intenção inferida. Que outra motivação cabe nos fatos?",
    "observacional": "Compare com a linha de base. Que sinal esperado faltou e como foi medido?",
    "abducao": "Compare duas causas plausíveis e indique o teste mais barato que as distingue.",
    "estrategico": "Quem decide, o que ganha e como uma reação da contraparte mudaria a escolha?",
    "reverso": "Parta do objetivo, identifique o pré-requisito crítico e uma alternativa se ele falhar.",
    "forense": "Reconstrua a sequência pelas fontes. Separe evidência independente de repetição.",
    "sistemico": "Qual gargalo ou efeito de segunda ordem surge se a proposta funcionar?",
    "contrafactual": "Qual mudança mínima de premissa inverteria a recomendação?",
    "inducao": "Informe amostra, período e viés. Compare a taxa com uma base pertinente.",
    "deducao": "Teste se as premissas implicam a conclusão. Busque um contraexemplo.",
}

PADROES = {
    "pesquisador": ("observacional", "inducao"),
    "estrategista": ("estrategico", "sistemico"),
    "analista": ("inducao", "abducao"),
    "auditor": ("forense", "contrafactual"),
}


def metodos(fluxo: Fluxo, pid: str) -> tuple[str, ...]:
    p = fluxo.passos[pid]
    if not fluxo.adaptativo or p.agente == "humano" or p.comando or p.efeito == "externo":
        return ()
    if p.metodos is not None:
        return tuple(p.metodos)
    if p.verifica:
        return ("forense", "contrafactual")
    if any(a.testado_por == pid for a in fluxo.axiomas):
        return ("inducao", "abducao")
    return PADROES.get(p.agente, ())


def orientacao(fluxo: Fluxo, pid: str) -> str:
    chaves = metodos(fluxo, pid)
    if not chaves:
        return ""
    linhas = ["# Critério de decisão"]
    if fluxo.prioridades:
        linhas.append("Entre opções que respeitam os dogmas, priorize nesta ordem: "
                      + " > ".join(fluxo.prioridades))
    linhas.extend(f"- {k}: {METODOS[k]}" for k in chaves)
    linhas.append("Registre só a evidência ou lacuna que muda a decisão. Preserve todos os testes do passo.")
    if CRIATIVOS.keys() & set(chaves):
        linhas.append("Se a alternativa mudar uma decisão, use uma única linha de até 480 caracteres: "
                      "IDEIA: tese atual | alternativa | previsão distinta | teste barato. "
                      "Sem ganho, omita. Preserve dados, regras e entrega principal. Não execute a ideia.")
    return "\n".join(linhas)


def explorar(fluxo: Fluxo, pid: str) -> bool:
    return bool(CRIATIVOS.keys() & set(metodos(fluxo, pid)))


def separar_ideia(saida: str) -> tuple[str, str]:
    """Separa uma sugestão humana dos dados usados pelo restante da fila."""
    linhas = saida.splitlines(keepends=True)
    ideias = [l for l in linhas if l.strip().lstrip("-*• ").upper().startswith("IDEIA:")]
    if not ideias:
        return saida, ""
    ideia = ideias[0].strip()
    campos = ideia.split(":", 1)[1].split("|")
    if len(ideias) > 1 or len(ideia) > 480 or len(campos) != 4 or not all(x.strip() for x in campos):
        raise ValueError("use uma única IDEIA de até 480 caracteres com quatro campos separados por |")
    entrega = "".join(l for l in linhas if l not in ideias)
    if not entrega.strip():
        raise ValueError("a IDEIA veio sem a entrega do passo")
    return entrega, ideia


def fontes(fluxo: Fluxo, pid: str) -> list[str]:
    """Candidatos em ordem de declaração. A fila só envia os já concluídos."""
    p = fluxo.passos[pid]
    ids = set(fluxo.predecessores()[pid]) | set(p.contexto_extra)
    requisitos = set(p.requer)
    for regra in [*fluxo.dogmas, *fluxo.regras]:
        if regra.se in p.produz:
            requisitos.update(regra.entao_antes)
    for q in fluxo.passos.values():
        if requisitos.intersection(q.produz) or set(p.verifica).intersection(q.riscos):
            ids.add(q.id)
    return [q for q in fluxo.passos if q != pid and q in ids]
