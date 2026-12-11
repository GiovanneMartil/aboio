"""aboio: conduz agentes por fluxos auditados com lógica modal."""

from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path

from . import aviso, fila, inducao, modal, raciocinio

RAIZ = fila.RAIZ


def _cfg(caminho: str | None) -> dict:
    arq = Path(caminho) if caminho else RAIZ / "aboio.toml"
    if not arq.exists():
        arq = RAIZ / "aboio.exemplo.toml"
    with arq.open("rb") as f:
        return tomllib.load(f)


def _base(cfg: dict) -> Path:
    return (RAIZ / cfg.get("estado", {}).get("pasta", "estado")).resolve()


def _memoria(a) -> dict:
    return inducao.resumir(inducao.carregar(_base(_cfg(a.config))))


def cmd_auditar(a) -> int:
    pior = 0
    memoria = _memoria(a)
    for caminho in a.fluxos:
        fluxo = modal.carregar(caminho)
        achados = modal.auditar(fluxo) + inducao.achados(fluxo, memoria)
        if a.json:
            print(json.dumps([vars(x) for x in achados], ensure_ascii=False, indent=2))
        else:
            print(modal.relatorio_md(fluxo, achados))
            print(inducao.secao_md(fluxo, memoria))
        if any(x.severidade == "alta" for x in achados):
            pior = 1
    return pior


def cmd_plano(a) -> int:
    fluxo = modal.carregar(a.fluxo)
    print("| Passo | Métodos adicionais | Fontes candidatas |")
    print("|---|---|---|")
    for pid, p in fluxo.passos.items():
        metodos = ", ".join(raciocinio.metodos(fluxo, pid)) or "—"
        fontes = "todas as concluídas"
        if fluxo.adaptativo:
            fontes = ", ".join(raciocinio.fontes(fluxo, pid)) or "—"
        if p.agente == "humano":
            fontes = "decisão humana"
        print(f"| {pid} | {metodos} | {fontes} |")
    if fluxo.adaptativo:
        print(f"\nLimite conjunto de saídas anteriores: {fluxo.limite_contexto} caracteres por passo.")
    return 0


def cmd_grafo(a) -> int:
    fluxo = modal.carregar(a.fluxo)
    achados = modal.auditar(fluxo)
    marcados = {x.passo for x in achados if x.severidade == "alta"}
    print("flowchart TD")
    for p in fluxo.passos.values():
        forma = ("{{", "}}") if p.agente == "humano" else ("[/", "/]") if p.efeito == "externo" else ("[", "]")
        rotulo = f"{p.id}<br/><small>{p.agente}{' · off' if p.offline else ''}</small>"
        print(f'    {p.id}{forma[0]}"{rotulo}"{forma[1]}')
        for n in p.proximos:
            print(f"    {p.id} --> {n}")
    for pid in marcados:
        print(f"    style {pid} stroke:#d33,stroke-width:3px")
    return 0


def cmd_iniciar(a) -> int:
    cfg = _cfg(a.config)
    fluxo = modal.carregar(a.fluxo)
    barreiras = modal.bloqueia(modal.auditar(fluxo), forcar=a.forcar)
    if barreiras:
        dogmas = [x for x in barreiras if x.dogma]
        if dogmas:
            print(f"Recusado: {len(dogmas)} dogma(s) violado(s); nem --forcar passa:", file=sys.stderr)
            for x in dogmas:
                print(f"  {x.regra} em {x.passo}: {x.formula}", file=sys.stderr)
        else:
            print(f"Recusado: {len(barreiras)} achado(s) de severidade alta. Rode `aboio auditar {a.fluxo}` "
                  "ou use --forcar.", file=sys.stderr)
        return 2
    exe = fila.Execucao.criar(_base(cfg), Path(a.fluxo), a.tema)
    print(exe.dados["id"])
    return 0


def cmd_retomar(a) -> int:
    cfg = _cfg(a.config)
    r = fila.retomar(_base(cfg), cfg, off=a.off, ident=a.execucao)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    return 0


def cmd_aprovar(a) -> int:
    cfg = _cfg(a.config)
    fila.aprovar(_base(cfg), a.execucao, a.passo, a.nota or "")
    print(f"{a.execucao}/{a.passo} aprovado. Rode `aboio retomar` para seguir.")
    return 0


def cmd_reabrir(a) -> int:
    cfg = _cfg(a.config)
    fila.reabrir(_base(cfg), a.execucao, a.passo)
    print(f"{a.execucao}/{a.passo} voltou para a fila.")
    return 0


def cmd_inducao(a) -> int:
    memoria = _memoria(a)
    if not memoria:
        print("Memória vazia: ainda nenhum AXIOMA/RISCO respondido em execuções.")
        return 0
    print("| Tipo | Proposição | Casos | Sucesso / falha | Confiança | Sequência | Veredito |")
    print("|---|---|---|---|---|---|---|")
    for est in sorted(memoria.values(), key=lambda e: (e.tipo, e.confianca)):
        seq = f"+{est.sequencia}" if est.sequencia > 0 else str(est.sequencia)
        print(f"| {est.tipo} | `{est.chave}` | {est.casos} | {est.sucessos} / {est.falhas} | "
              f"{est.confianca:.2f} | {seq} | {est.veredito} |")
    return 0


def cmd_status(a) -> int:
    cfg = _cfg(a.config)
    for e in fila.listar(_base(cfg)):
        cont = " ".join(f"{k}={v}" for k, v in sorted(e["contagem"].items()))
        espera = f" | esperando você: {', '.join(e['esperando'])}" if e["esperando"] else ""
        print(f"{e['id']} | {e['tema']} | {cont}{espera}")
        for pid, ideia in e["ideias"].items():
            print(f"  [hipótese de {pid}] {ideia}")
    return 0


def cmd_avisar(a) -> int:
    cfg = _cfg(a.config)
    falhas = aviso.avisar(cfg.get("aviso", {}), "aboio: teste", a.texto, log=_base(cfg) / "avisos.log")
    print("ok" if not falhas else f"falharam: {', '.join(falhas)}")
    return 1 if falhas else 0


def cmd_agendar(a) -> int:
    py = sys.executable
    tr = f'cmd /c cd /d "{RAIZ}" && "{py}" -m aboio retomar --off'
    print("Cole no PowerShell para criar a tarefa (roda a cada "
          f"{a.cada} min, só passos offline):\n")
    print(f'schtasks /Create /SC MINUTE /MO {a.cada} /TN "aboio-retomar" /TR \'{tr}\' /F')
    print('\nPara remover: schtasks /Delete /TN "aboio-retomar" /F')
    return 0


def main(argv: list[str] | None = None) -> int:
    for fluxo_saida in (sys.stdout, sys.stderr):
        if hasattr(fluxo_saida, "reconfigure"):
            fluxo_saida.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="aboio", description=__doc__)
    p.add_argument("--config", help="caminho do aboio.toml")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("auditar", help="auditoria modal de um ou mais fluxos")
    s.add_argument("fluxos", nargs="+")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_auditar)

    s = sub.add_parser("plano", help="mostra métodos e fontes sem chamar agentes")
    s.add_argument("fluxo")
    s.set_defaults(fn=cmd_plano)

    s = sub.add_parser("grafo", help="mermaid do fluxo, brechas altas em vermelho")
    s.add_argument("fluxo")
    s.set_defaults(fn=cmd_grafo)

    s = sub.add_parser("iniciar", help="cria uma execução (recusa fluxo com brecha alta)")
    s.add_argument("fluxo")
    s.add_argument("--tema", required=True)
    s.add_argument("--forcar", action="store_true")
    s.set_defaults(fn=cmd_iniciar)

    s = sub.add_parser("retomar", help="roda o que estiver pronto e avisa")
    s.add_argument("--off", action="store_true", help="você está off: só passos offline = true")
    s.add_argument("--execucao")
    s.set_defaults(fn=cmd_retomar)

    s = sub.add_parser("aprovar", help="você aprova um portão humano")
    s.add_argument("execucao")
    s.add_argument("passo")
    s.add_argument("--nota")
    s.set_defaults(fn=cmd_aprovar)

    s = sub.add_parser("reabrir", help="devolve à fila um passo bloqueado ou falho")
    s.add_argument("execucao")
    s.add_argument("passo")
    s.set_defaults(fn=cmd_reabrir)

    s = sub.add_parser("inducao", help="o que as execuções passadas dizem sobre axiomas e riscos")
    s.set_defaults(fn=cmd_inducao)

    s = sub.add_parser("status", help="lista execuções e o que espera você")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("avisar", help="testa os canais de aviso")
    s.add_argument("texto", nargs="?", default="teste do aboio")
    s.set_defaults(fn=cmd_avisar)

    s = sub.add_parser("agendar", help="mostra o comando do Agendador de Tarefas")
    s.add_argument("--cada", type=int, default=30, help="minutos")
    s.set_defaults(fn=cmd_agendar)

    a = p.parse_args(argv)
    try:
        return a.fn(a)
    except ValueError as erro:
        print(f"Recusado: {erro}", file=sys.stderr)
        return 2
