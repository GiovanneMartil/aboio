"""Compara prompts completos em fluxos lineares sem runner, rede nem escrita em estado/."""

import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from aboio import fila

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def medir(arquivo: Path, tamanho: int, adaptativo: bool) -> int:
    total = 0
    with tempfile.TemporaryDirectory() as pasta:
        e = fila.Execucao.criar(Path(pasta), arquivo, "benchmark")
        e.fluxo.adaptativo = adaptativo
        for pid, passo in e.fluxo.passos.items():
            if passo.agente != "humano" and not passo.comando:
                total += len(e.montar_prompt(pid))
            e.concluir(pid, "aprovado" if passo.agente == "humano" else "x" * tamanho)
    return total


if __name__ == "__main__":
    from datetime import datetime

    with patch.object(fila, "agora", return_value=datetime(2026, 1, 1)):
        for nome in ("carrossel-semanal", "revisao-semanal-gestao"):
            arquivo = fila.RAIZ / "fluxos" / f"{nome}.toml"
            for tamanho in (200, 2000, 8000):
                antigo = medir(arquivo, tamanho, False)
                novo = medir(arquivo, tamanho, True)
                print(f"{nome} | {tamanho} caracteres/saída | {antigo} → {novo} | {(novo/antigo-1):+.1%}")
