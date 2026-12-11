import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from aboio import fila, inducao, modal

RAIZ = Path(__file__).resolve().parent.parent
AGORA = datetime(2026, 12, 11, 12, 0, 0)


def ev(tipo, chave, resultado, dias_atras=0):
    return {"ts": (AGORA - timedelta(days=dias_atras)).isoformat(timespec="seconds"),
            "tipo": tipo, "chave": chave, "resultado": resultado}


class TestResumo(unittest.TestCase):
    def test_laplace_sem_peso_de_tempo(self):
        m = inducao.resumir([ev("axioma", "a", "refutado")] * 3, agora=AGORA)
        est = m[("axioma", "a")]
        self.assertAlmostEqual(est.confianca, 1 / 5)
        self.assertEqual((est.casos, est.falhas, est.sequencia), (3, 3, -3))
        self.assertEqual(est.veredito, "frágil")

    def test_consolidado(self):
        est = inducao.resumir([ev("axioma", "a", "mantido")] * 6, agora=AGORA)[("axioma", "a")]
        self.assertAlmostEqual(est.confianca, 7 / 8)
        self.assertEqual(est.veredito, "consolidado")

    def test_pouca_evidencia(self):
        est = inducao.resumir([ev("axioma", "a", "refutado")] * 2, agora=AGORA)[("axioma", "a")]
        self.assertEqual(est.veredito, "pouca evidência")

    def test_passado_recente_pesa_mais(self):
        velhos = [ev("axioma", "a", "refutado", dias_atras=365)] * 3
        novos = [ev("axioma", "a", "mantido")] * 3
        est = inducao.resumir(velhos + novos, agora=AGORA)[("axioma", "a")]
        self.assertGreater(est.confianca, 0.75)
        self.assertEqual(est.sequencia, 3)

    def test_risco_recorrente(self):
        eventos = [ev("risco", "promessa_de_resultado", "falha")] * 3 + [ev("risco", "promessa_de_resultado", "ok")]
        est = inducao.resumir(eventos, agora=AGORA)[("risco", "promessa_de_resultado")]
        self.assertEqual(est.veredito, "recorrente")


class TestAchados(unittest.TestCase):
    def setUp(self):
        self.fluxo = modal.carregar(RAIZ / "fluxos/carrossel-semanal.toml")

    def test_r12_e_r13(self):
        memoria = inducao.resumir(
            [ev("axioma", "conteudo_denso_gera_salvamento", "refutado")] * 4
            + [ev("axioma", "publico_esta_no_instagram", "mantido")] * 6
            + [ev("risco", "promessa_de_resultado", "falha")] * 3, agora=AGORA)
        a = {(x.regra, x.severidade, x.passo) for x in inducao.achados(self.fluxo, memoria)}
        self.assertIn(("R12-inducao", "media", "metricas"), a)     # A2 frágil
        self.assertIn(("R12-inducao", "baixa", "pesquisa"), a)     # A1 consolidado
        self.assertIn(("R13-recorrente", "media", "roteiro"), a)
        self.assertFalse(modal.bloqueia(inducao.achados(self.fluxo, memoria), forcar=False))

    def test_secao_ordena_por_prioridade(self):
        memoria = inducao.resumir([ev("axioma", "publico_esta_no_instagram", "mantido")] * 6
                                  + [ev("axioma", "conteudo_denso_gera_salvamento", "refutado")] * 4, agora=AGORA)
        md = inducao.secao_md(self.fluxo, memoria)
        self.assertLess(md.index("| A2 |"), md.index("| A1 |"))  # A2: raio 7 × 0,83 > A1: raio 8 × 0,12

    def test_extrair_linhas_do_agente(self):
        passo = self.fluxo.passos["curral"]
        saida = ("Variáveis...\n- RISCO plagio: OK\nRISCO promessa_de_resultado: FALHA slide 3\n"
                 "RISCO inventado: OK\nAXIOMA A1: MANTIDO (não é deste passo)\n")
        eventos = inducao.extrair(saida, passo, self.fluxo, "x", AGORA.isoformat())
        self.assertEqual([(e["chave"], e["resultado"]) for e in eventos],
                         [("plagio", "ok"), ("promessa_de_resultado", "falha")])
        self.assertEqual(eventos[1]["evidencia"], "slide 3")


class TestFilaGravaMemoria(unittest.TestCase):
    def test_execucoes_alimentam_a_memoria(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            script = ("import sys; p=sys.stdin.read(); "
                      "print('AXIOMA A1: MANTIDO 70% no Instagram' if 'AXIOMA <id>' in p else 'ok')")
            cfg = {"runner": {"comando": [sys.executable, "-c", script], "espera_s": 0}, "aviso": {"canais": []}}
            for _ in range(3):
                fila.Execucao.criar(base, RAIZ / "fluxos/radar-tendencias.toml", "x")
                fila.retomar(base, cfg, off=True)
            est = inducao.resumir(inducao.carregar(base))[("axioma", "trinta_dias_bastam")]
            self.assertEqual((est.casos, est.sucessos), (3, 3))

    def test_linha_corrompida_nao_derruba(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / inducao.ARQUIVO).write_text('{"quebrado"\n', encoding="utf-8")
            self.assertEqual(inducao.carregar(base), [])


if __name__ == "__main__":
    unittest.main()
