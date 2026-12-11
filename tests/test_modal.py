import unittest
from pathlib import Path

from aboio import modal

RAIZ = Path(__file__).resolve().parent.parent


def regras(achados):
    return {(a.regra, a.passo) for a in achados}


class TestFluxosDoRepo(unittest.TestCase):
    def test_fluxos_reais_sem_achados(self):
        for arq in (RAIZ / "fluxos").glob("*.toml"):
            with self.subTest(arq=arq.name):
                self.assertEqual(modal.auditar(modal.carregar(arq)), [])

    def test_exemplo_com_brechas_acusa_tudo(self):
        r = regras(modal.auditar(modal.carregar(RAIZ / "fluxos/exemplos/com-brechas.toml")))
        for esperado in [("R1-brecha", "publicar"), ("R2-impossivel", "roteiro"), ("R6-deontico", "publicar"),
                         ("R6-offline", "publicar"), ("R8-laco", "refazer"), ("R0-inalcancavel", "orfao"),
                         ("R5-ponto-cego", "pesquisa"), ("R9-tardia", "publicar"),
                         ("R10-desperdicio", "roteiro"), ("R7-dogma", "publicar"),
                         ("R11-axioma", "pesquisa")]:
            self.assertIn(esperado, r)


class TestSemantica(unittest.TestCase):
    def fluxo(self, passos, **meta):
        return modal.de_dict({"fluxo": {"inicio": passos[0]["id"], **meta}, "passo": passos})

    def test_necessario_e_intersecao_dos_ramos(self):
        f = self.fluxo([
            {"id": "a", "proximos": ["b", "c"]},
            {"id": "b", "produz": ["x", "y"], "proximos": ["d"]},
            {"id": "c", "produz": ["x"], "proximos": ["d"]},
            {"id": "d", "requer": ["y"]},
        ])
        nec, pos = modal.semantica(f)
        self.assertEqual(nec["d"], {"x"})
        self.assertEqual(pos["d"], {"x", "y"})
        self.assertIn(("R1-brecha", "d"), regras(modal.auditar(f)))

    def test_laco_com_saida_nao_e_r8(self):
        f = self.fluxo([
            {"id": "a", "produz": ["x"], "proximos": ["b"]},
            {"id": "b", "proximos": ["a", "c"]},
            {"id": "c"},
        ])
        self.assertNotIn("R8-laco", {a.regra for a in modal.auditar(f)})

    def test_regra_do_usuario(self):
        f = modal.de_dict({
            "fluxo": {"inicio": "a"},
            "passo": [{"id": "a", "produz": ["publicado"]}],
            "regra": [{"se": "publicado", "entao_antes": ["fonte_citada"]}],
        })
        self.assertIn(("R7-regra", "a"), regras(modal.auditar(f)))

    def test_objetivo_nao_garantido(self):
        f = self.fluxo([
            {"id": "a", "proximos": ["b", "c"]},
            {"id": "b", "produz": ["g"]},
            {"id": "c"},
        ], objetivo=["g"])
        self.assertIn(("R3-objetivo", "c"), regras(modal.auditar(f)))

    def test_axioma_vale_desde_o_inicio_e_tem_raio_de_queda(self):
        f = modal.de_dict({
            "fluxo": {"inicio": "a"},
            "axioma": [{"id": "A1", "afirma": "ax", "testado_por": "c"}],
            "passo": [{"id": "a", "requer": ["ax"], "produz": ["x"], "proximos": ["b"]},
                      {"id": "b", "requer": ["x"], "produz": ["y"], "proximos": ["c"]},
                      {"id": "c", "requer": ["y"]}],
        })
        nec, _ = modal.semantica(f)
        self.assertIn("ax", nec["a"])
        self.assertEqual(modal.auditar(f), [])
        self.assertEqual(modal.raio_de_queda(f, "ax"), ["a", "b", "c"])

    def test_axioma_sem_teste_e_r11(self):
        f = modal.de_dict({"fluxo": {"inicio": "a"}, "axioma": [{"id": "A1", "afirma": "ax"}],
                           "passo": [{"id": "a", "requer": ["ax"]}]})
        self.assertIn(("R11-axioma", "a"), regras(modal.auditar(f)))

    def test_dogma_resiste_a_forcar_regra_nao(self):
        base = {"fluxo": {"inicio": "a"}, "passo": [{"id": "a", "produz": ["publicado"]}]}
        com_regra = modal.de_dict({**base, "regra": [{"se": "publicado", "entao_antes": ["ok"]}]})
        com_dogma = modal.de_dict({**base, "dogma": [{"id": "D1", "se": "publicado", "entao_antes": ["ok"]}]})
        self.assertEqual(modal.bloqueia(modal.auditar(com_regra), forcar=True), [])
        self.assertTrue(modal.bloqueia(modal.auditar(com_dogma), forcar=True))

    def test_dogma_embutido_publicar_sem_aprovacao(self):
        f = modal.de_dict({"fluxo": {"inicio": "a"}, "passo": [{"id": "a", "efeito": "externo"}]})
        self.assertTrue(all(a.dogma for a in modal.bloqueia(modal.auditar(f), forcar=True)))
        self.assertTrue(modal.bloqueia(modal.auditar(f), forcar=True))

    def test_validacao(self):
        with self.assertRaises(modal.FluxoInvalido):
            modal.de_dict({"fluxo": {"inicio": "a"}, "passo": [{"id": "a", "proximos": ["z"]}]})
        with self.assertRaises(modal.FluxoInvalido):
            modal.de_dict({"fluxo": {"inicio": "a"}, "passo": [{"id": "a", "efeito": "magia"}]})


if __name__ == "__main__":
    unittest.main()
