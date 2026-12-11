import sys
import tempfile
import unittest
from pathlib import Path

from aboio import fila

RAIZ = Path(__file__).resolve().parent.parent


def cfg(script: str) -> dict:
    return {"runner": {"comando": [sys.executable, "-c", script], "tentativas": 2, "espera_s": 0},
            "aviso": {"canais": []}}


# Simula o contrato de saída do modelo nos fluxos com vereditos obrigatórios.
ECO = r"""
import sys
for bloco in sys.stdin.read().split("\n\n---\n\n"):
    if bloco.startswith("Verifique cada risco"):
        for risco in bloco.splitlines()[1:]:
            print(f"RISCO {risco[2:]}: OK")
    elif bloco.startswith("Teste cada axioma"):
        for axioma in bloco.splitlines()[1:]:
            print(f"AXIOMA {axioma[2:].split(':')[0]}: MANTIDO")
print("feito")
"""


class TestFila(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_radar_off_para_no_humano_e_retoma_apos_aprovar(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/radar-tendencias.toml", "leilão de imóveis")
        r = fila.retomar(self.base, cfg(ECO), off=True)
        self.assertEqual(len(r["feitos"]), 3)
        self.assertEqual(r["humano"], [f"{exe.dados['id']}/decidir"])
        prompt = (exe.pasta / "prompts" / "curral.md").read_text(encoding="utf-8")
        self.assertIn("RISCO", prompt)
        self.assertIn("Saída de `sintese`", prompt)
        fila.aprovar(self.base, exe.dados["id"], "decidir", "vai a oportunidade 2")
        self.assertFalse(fila.Execucao(exe.pasta).aberta())

    def test_carrossel_off_nunca_publica(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/carrossel-semanal.toml", "ITBI")
        fila.retomar(self.base, cfg(ECO), off=True)
        e = fila.Execucao(exe.pasta)
        self.assertEqual(e.status("portao"), fila.HUMANO)
        self.assertEqual(e.status("publicar"), fila.PENDENTE)
        fila.aprovar(self.base, exe.dados["id"], "portao")
        fila.retomar(self.base, cfg(ECO), off=True)
        e = fila.Execucao(exe.pasta)
        self.assertEqual(e.status("publicar"), fila.HUMANO)  # externo + você off: espera
        fila.retomar(self.base, cfg(ECO), off=False)
        e = fila.Execucao(exe.pasta)
        self.assertEqual(e.status("publicar"), fila.FEITO)
        self.assertEqual(e.status("metricas"), fila.PENDENTE)  # apos_h = 48
        self.assertTrue(e.aberta())

    def test_bloqueio_para_e_espera_voce(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/radar-tendencias.toml", "x")
        r = fila.retomar(self.base, cfg("print('BLOQUEIO: fonte fora do ar')"), off=True)
        self.assertEqual(fila.Execucao(exe.pasta).status("coleta"), fila.HUMANO)
        self.assertTrue(r["bloqueios"])

    def test_falha_tenta_de_novo_e_desiste(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/radar-tendencias.toml", "x")
        r = fila.retomar(self.base, cfg("import sys; sys.exit(3)"), off=True)
        e = fila.Execucao(exe.pasta)
        self.assertEqual(e.status("coleta"), fila.FALHOU)
        self.assertEqual(e.dados["passos"]["coleta"]["tentativas"], 2)
        self.assertTrue(r["falhas"])

    def test_axioma_refutado_para_a_fila_e_mostra_o_raio(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/carrossel-semanal.toml", "x")
        self.assertIn("publico_esta_no_instagram", exe.dados["fatos"])
        r = fila.retomar(self.base, cfg("print('AXIOMA A1: REFUTADO publico migrou para o TikTok')"), off=True)
        e = fila.Execucao(exe.pasta)
        self.assertEqual(e.status("pesquisa"), fila.HUMANO)
        self.assertEqual(e.dados["axiomas_refutados"], ["A1"])
        self.assertNotIn("publico_esta_no_instagram", e.dados["fatos"])
        self.assertIn("estrategia", r["bloqueios"][0])
        prompt = (exe.pasta / "prompts" / "pesquisa.md").read_text(encoding="utf-8")
        self.assertIn("AXIOMA <id>: MANTIDO", prompt)
        self.assertIn("DOGMA D1", prompt)

    def test_passo_ferramenta_roda_comando_proprio(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/maquina-vigiada.toml", "noite")
        e = fila.Execucao(exe.pasta)
        e.fluxo.passos["retrato"].comando = [sys.executable, "-c", "print('nada novo na maquina')"]
        e.dados["fluxo_bruto"]["passo"][0]["comando"] = e.fluxo.passos["retrato"].comando
        e.salvar()
        fila.retomar(self.base, cfg("import sys; sys.stdin.read(); print('AXIOMA A1: MANTIDO')"), off=True)
        e = fila.Execucao(exe.pasta)
        self.assertIn("nada novo", (exe.pasta / "saidas" / "retrato.md").read_text(encoding="utf-8"))
        self.assertEqual(e.status("curral"), fila.FEITO)
        self.assertFalse(e.aberta())

    def test_camada_local_entra_no_prompt(self):
        from unittest.mock import patch
        agentes = self.base / "agentes"
        (agentes / "local").mkdir(parents=True)
        (agentes / "pesquisador.md").write_text("PAPEL PUBLICO", encoding="utf-8")
        (agentes / "local" / "pesquisador.md").write_text("REGRA DA CASA", encoding="utf-8")
        exe = fila.Execucao.criar(self.base / "estado", RAIZ / "fluxos/radar-tendencias.toml", "x")
        with patch.object(fila, "AGENTES", agentes):
            prompt = exe.montar_prompt("coleta")
        self.assertIn("PAPEL PUBLICO", prompt)
        self.assertIn("REGRA DA CASA", prompt)

    def test_lock_impede_rodada_paralela(self):
        (self.base / ".lock").write_text("123")
        self.assertEqual(fila.retomar(self.base, cfg(ECO), off=True), {"ocupado": True})

    def test_modo_ensaio_sem_runner(self):
        exe = fila.Execucao.criar(self.base, RAIZ / "fluxos/radar-tendencias.toml", "x")
        fila.retomar(self.base, {"runner": {}, "aviso": {"canais": []}}, off=True)
        saida = (exe.pasta / "saidas" / "coleta.md").read_text(encoding="utf-8")
        self.assertIn("modo ensaio", saida)


if __name__ == "__main__":
    unittest.main()
