import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aboio import fila, inducao, modal, raciocinio

FLUXOS = Path(__file__).resolve().parents[1] / "fluxos"
GESTAO = FLUXOS / "revisao-semanal-gestao.toml"
CARROSSEL = FLUXOS / "carrossel-semanal.toml"
CFG = {"runner": {"comando": ["simulado"]}, "aviso": {"canais": []}}
IDEIA = "IDEIA: faltam leads | falta capacidade | fila sobe | medir tempo até a resposta"


class TestPlano(unittest.TestCase):
    def test_metodos_e_fontes_do_carrossel(self):
        f = modal.carregar(CARROSSEL)
        self.assertEqual(raciocinio.metodos(f, "estrategia"), ("comportamental", "estrategico"))
        self.assertEqual(raciocinio.metodos(f, "publicar"), ())
        self.assertEqual(raciocinio.metodos(f, "portao"), ())
        self.assertEqual(raciocinio.fontes(f, "design"), ["roteiro"])
        self.assertEqual(raciocinio.fontes(f, "curral"), ["pesquisa", "estrategia", "roteiro", "design"])
        self.assertEqual(raciocinio.fontes(f, "publicar"), ["pesquisa", "roteiro", "design", "curral", "portao"])
        self.assertEqual(raciocinio.fontes(f, "metricas"), ["estrategia", "publicar"])

    def test_escolha_por_contrato(self):
        f = modal.carregar(GESTAO)
        self.assertEqual(raciocinio.metodos(f, "cisnes"), ("forense", "contrafactual"))
        self.assertEqual(raciocinio.metodos(f, "plano"), ("reverso", "sistemico"))
        self.assertIn("impacto no gargalo", raciocinio.orientacao(f, "plano"))
        self.assertNotIn("IDEIA:", raciocinio.orientacao(f, "cisnes"))
        self.assertIn("IDEIA:", raciocinio.orientacao(f, "diagnostico"))

    def test_validacao(self):
        for opcoes in ({"metodos": ["inv"]}, {"metodos": ["forense"] * 2},
                       {"metodos": ["forense", "deducao", "reverso"]}, {"contexto_extra": ["ausente"]},
                       {"metodos": ["inversao", "analogia"]}, {"metodos": ["analogia"], "agente": "humano"},
                       {"metodos": ["analogia"], "efeito": "externo"},
                       {"metodos": ["contrainducao"], "verifica": ["r"]}):
            with self.subTest(opcoes=opcoes), self.assertRaises(modal.FluxoInvalido):
                modal.de_dict({"fluxo": {"inicio": "a", "adaptativo": True}, "passo": [{"id": "a", **opcoes}]})

    def test_orcamento_invalido(self):
        for valor in [True, -1, 0, "500"]:
            with self.subTest(valor=valor), self.assertRaises(modal.FluxoInvalido):
                modal.de_dict({"fluxo": {"inicio": "a", "adaptativo": True, "limite_contexto": valor},
                               "passo": [{"id": "a"}]})

    def test_caminho_curto_sem_vigia_mesmo_com_laco(self):
        f = modal.de_dict({"fluxo": {"inicio": "origem"}, "passo": [
            {"id": "origem", "riscos": ["r"], "proximos": ["vigia", "atalho"]},
            {"id": "vigia", "verifica": ["r"], "proximos": ["portao"]},
            {"id": "atalho", "proximos": ["atalho", "portao"]},
            {"id": "portao", "agente": "humano", "produz": ["aprovado_humano"], "proximos": ["publicar"]},
            {"id": "publicar", "efeito": "externo", "requer": ["aprovado_humano"]}]})
        achados = modal.bloqueia(modal.auditar(f))
        self.assertEqual([a.regra for a in achados], ["R9-tardia"])
        self.assertIn("origem → atalho → portao → publicar", achados[0].explicacao)
        f.passos["atalho"].verifica = ["r"]
        self.assertEqual(modal.auditar(f), [])

    def test_ideia_opcional_e_formato(self):
        self.assertEqual(raciocinio.separar_ideia("texto"), ("texto", ""))
        for s in (IDEIA, "texto\nIDEIA: faltou", f"texto\n{IDEIA}\n{IDEIA}", "texto\n" + IDEIA + "x" * 480):
            with self.assertRaises(ValueError):
                raciocinio.separar_ideia(s)


class TestFilaAdaptativa(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def criar(self, fluxo=GESTAO):
        return fila.Execucao.criar(self.base, fluxo, "teste")

    def rodar(self, *saidas):
        with patch.object(fila, "_rodar_runner", side_effect=[(True, s) for s in saidas]) as runner:
            resultado = fila.retomar(self.base, CFG, off=True)
            self.assertEqual(runner.call_count, len(saidas))
            return resultado

    def test_ideia_fica_somente_para_decisao_humana(self):
        e = self.criar()
        resultado = self.rodar("números", "diagnóstico\n" + IDEIA,
                               "RISCO dado_incompleto: OK\nRISCO premissa_fragil: OK\nAXIOMA A1: MANTIDO", "plano")
        self.assertEqual(len(resultado["feitos"]), 4)
        self.assertEqual(fila.listar(self.base)[0]["ideias"], {"diagnostico": IDEIA})
        atual = fila.Execucao(e.pasta)
        self.assertNotIn(IDEIA, atual.dados["fatos"])
        self.assertNotIn(IDEIA, atual.montar_prompt("cisnes"))
        self.assertNotIn(IDEIA, str(inducao.carregar(self.base)))
        self.assertEqual(atual.status("decidir"), fila.HUMANO)
        self.assertEqual(atual.dados["passos"]["plano"]["metodos"], ["reverso", "sistemico"])

    def test_alerta_fora_do_contrato_para_sem_alterar_memoria(self):
        self.criar()
        r = self.rodar("AXIOMA A1: REFUTADO rastreio falhou")
        self.assertIn("fora do contrato", r["bloqueios"][0])
        self.assertEqual(inducao.carregar(self.base), [])

    def test_premissa_assumida_fora_dos_fatos_garantidos(self):
        e = self.criar()
        prompt = e.montar_prompt("numeros")
        self.assertIn("Fatos já garantidos: —", prompt)
        self.assertIn("AXIOMA A1: assumimos", prompt)

    def test_omissao_nao_vale_ok(self):
        e = self.criar(CARROSSEL)
        r = self.rodar("AXIOMA A1: OK")
        self.assertIn("sem veredito válido: A1", r["bloqueios"][0])
        self.assertEqual(inducao.carregar(self.base), [])
        self.assertEqual(fila.Execucao(e.pasta).status("pesquisa"), fila.HUMANO)

    def test_falha_para_sem_marcador_e_nao_repete(self):
        e = self.criar()
        r = self.rodar("dados", "tese", "RISCO dado_incompleto: FALHA lacuna")
        self.assertIn("FALHA lacuna", r["bloqueios"][0])
        self.rodar()
        self.assertEqual(len(inducao.carregar(self.base)), 1)
        self.assertNotIn("riscos_mapeados", fila.Execucao(e.pasta).dados["fatos"])
        for pid in ["cisnes", "decidir"]:
            with self.assertRaises(ValueError):
                fila.aprovar(self.base, e.dados["id"], pid)
        fila.reabrir(self.base, e.dados["id"], "cisnes")
        self.assertEqual(fila.Execucao(e.pasta).prontos(), ["cisnes"])

    def test_refutacao_com_bloqueio_remove_fato(self):
        e = self.criar(CARROSSEL)
        self.rodar("AXIOMA A1: REFUTADO migração\nBLOQUEIO: corrigir o público")
        atual = fila.Execucao(e.pasta)
        self.assertNotIn("publico_esta_no_instagram", atual.dados["fatos"])
        self.assertEqual(atual.dados["axiomas_refutados"], ["A1"])
        with self.assertRaises(ValueError):
            fila.reabrir(self.base, e.dados["id"], "pesquisa")

    def test_vereditos_opostos_nao_inflam_memoria(self):
        self.criar(CARROSSEL)
        r = self.rodar("AXIOMA A1: REFUTADO\nAXIOMA A1: MANTIDO")
        self.assertIn("repetido", r["bloqueios"][0])
        self.assertEqual([v["resultado"] for v in inducao.carregar(self.base)], ["refutado"])

    def test_excesso_de_contexto_nao_chama_modelo(self):
        e = self.criar()
        e.concluir("numeros", "x" * 24000)
        self.assertEqual(len(e.contexto("diagnostico")["numeros"]), 24000)
        e.concluir("diagnostico", "y")
        self.assertIn("24000", self.rodar()["bloqueios"][0])
        self.assertEqual(fila.Execucao(e.pasta).status("cisnes"), fila.HUMANO)

    def test_fonte_ausente_e_contexto_herdado(self):
        e = self.criar()
        e.concluir("numeros", "dados")
        (e.pasta / "saidas/numeros.md").unlink()
        self.assertIn("saída ausente", self.rodar()["bloqueios"][0])
        legado = self.criar(FLUXOS / "radar-tendencias.toml")
        legado.concluir("coleta", "x" * 15000)
        self.assertEqual(len(legado.contexto("sintese")["coleta"]), 12000)
