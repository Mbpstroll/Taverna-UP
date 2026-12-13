"""Botica (B-18 a B-22): remédio sem data, foto da cartela, "abri", etiquetas e alforjes."""
import os
import unittest
from datetime import date, timedelta

from tests import base
from tests.base import DADOS


def dias(n):
    return (date.today() + timedelta(days=n)).isoformat()


class TestSemData(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()

    def tearDown(self):
        base.fechar_tudo()

    def test_remedio_sem_data_fica_pra_conferir(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", None)
        item = self.e.itens("botica")[0]
        self.assertEqual(item["status"], "conferir")
        self.assertEqual(item["prazo"], "conferir a data")

    def test_sem_data_em_qualquer_local_fica_pra_conferir(self):
        # v0.3.1 (pedido do Miguel): vale em todos os locais, não só na botica
        self.e.adicionar("Arroz", "Grãos e massas", 1, "pacote", "despensa", None)
        self.assertEqual(self.e.itens("despensa")[0]["status"], "conferir")
        self.assertEqual(self.e.listar("despensa")["contagem"]["conferir"], 1)

    def test_nao_tem_validade_sai_do_conferir(self):
        arroz = self.e.adicionar("Arroz", "Grãos e massas", 1, "pacote", "despensa", None)
        self.e.marcar_sem_validade(arroz)
        item = self.e.itens("despensa")[0]
        self.assertEqual(item["status"], "sem")
        self.assertEqual(item["prazo"], "não tem validade")
        self.assertTrue(item["semValidade"])
        self.assertEqual(self.e.listar("despensa")["contagem"]["ok"], 1)
        self.assertEqual(self.e.pra_conferir(), [])

    def test_por_data_desliga_o_nao_tem_validade(self):
        sal = self.e.adicionar("Sal", "Temperos", 1, "kg", "despensa", None, sem_validade=True)
        self.assertEqual(self.e.itens("despensa")[0]["status"], "sem")
        self.e.editar(sal, "Sal", "Temperos", 1, "kg", "despensa", dias(300))
        self.e.editar(sal, "Sal", "Temperos", 1, "kg", "despensa", None)  # tirou a data de novo: volta pra conferir
        self.assertEqual(self.e.itens("despensa")[0]["status"], "conferir")

    def test_alforje_devolve_com_o_nao_tem_validade(self):
        from taverna.alforjes import Alforjes
        from types import SimpleNamespace
        a = Alforjes(SimpleNamespace(con=self.e.con))
        curativo = self.e.adicionar("Curativo", "Primeiros socorros", 2, "un", "botica", None, sem_validade=True)
        kit = a.criar("Mochila")
        a.colocar(kit, curativo)
        a.desmontar(kit)
        self.assertEqual(self.e.itens("botica")[0]["status"], "sem")

    def test_contagem_e_filtro_conferir(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", None)
        self.e.adicionar("Paracetamol", "Remédios", 1, "caixa", "botica", dias(90))
        r = self.e.listar("botica", "conferir")
        self.assertEqual(r["contagem"]["conferir"], 1)
        self.assertEqual(r["contagem"]["ok"], 1)
        self.assertEqual([i["nome"] for i in r["itens"]], ["Dipirona"])

    def test_conferir_nao_pulsa_nem_vira_alerta(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", None)
        vencidos, vencendo = self.e.alertas()
        self.assertEqual((vencidos, vencendo), ([], []))
        self.assertEqual(self.e.estados_cenario()["botica"]["status"], "ok")
        self.assertEqual([i["nome"] for i in self.e.pra_conferir()], ["Dipirona"])

    def test_digitar_a_data_tira_o_ponto(self):
        id_ = self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", None)
        self.e.editar(id_, "Dipirona", "Remédios", 1, "caixa", "botica", dias(200))
        self.assertEqual(self.e.itens("botica")[0]["status"], "ok")
        self.assertEqual(self.e.pra_conferir(), [])


class TestCartela(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()
        self.c = self.e.catalogo

    def tearDown(self):
        base.fechar_tudo()

    def test_foto_da_cartela_separada_da_caixa(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", None)
        item = self.c.achar("Dipirona")
        self.c.guardar_foto_arquivo(item, os.path.join(DADOS, "foto.jpg"))
        self.c.guardar_cartela_arquivo(item, os.path.join(DADOS, "foto2.png"))
        d = self.c.obter(item)
        self.assertTrue(d["foto"].endswith(".jpg"))
        self.assertTrue(d["fotoCartela"].endswith(".png"))
        self.assertTrue(d["remedio"])
        linha = self.e.itens("botica")[0]
        self.assertEqual((linha["foto"], linha["fotoCartela"]), (d["foto"], d["fotoCartela"]))

    def test_tirar_cartela_apaga_o_arquivo(self):
        item = self.c.resolver("Dipirona", local="botica")
        self.c.guardar_cartela_arquivo(item, os.path.join(DADOS, "foto2.png"))
        caminho = self.c.obter(item)["fotoCartela"]
        self.c.definir_cartela(item, "")
        self.assertEqual(self.c.obter(item)["fotoCartela"], "")
        self.assertFalse(os.path.exists(caminho))

    def test_cartela_so_aceita_imagem(self):
        item = self.c.resolver("Dipirona", local="botica")
        with self.assertRaises(ValueError):
            self.c.guardar_cartela_arquivo(item, os.path.join(base.RAIZ, "README.md"))

    def test_juntar_mantem_uma_cartela(self):
        a = self.c.resolver("Dipirona", local="botica")
        b = self.c.resolver("Novalgina", local="botica")
        self.c.guardar_cartela_arquivo(b, os.path.join(DADOS, "foto2.png"))
        self.c.juntar(a, b, a, a)
        self.assertTrue(self.c.obter(a)["fotoCartela"])

    def test_item_que_nao_e_remedio(self):
        item = self.c.resolver("Arroz", local="despensa")
        self.assertFalse(self.c.obter(item)["remedio"])


class TestAbri(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()

    def tearDown(self):
        base.fechar_tudo()

    def test_sugestao_pela_apresentacao(self):
        from taverna.estoque.abertura import sugerir_prazo
        self.assertEqual(sugerir_prazo("5 MG/ML SOL OFT CT FR GOT X 5 ML")["dias"], 28)
        self.assertEqual(sugerir_prazo("", "Colírio Moura Brasil")["tipo"], "colírio")
        self.assertEqual(sugerir_prazo("50 MG/ML PO P/ SUS OR CT FR X 150 ML")["dias"], 7)
        self.assertEqual(sugerir_prazo("XPE CT FR X 120 ML")["tipo"], "xarope")
        self.assertEqual(sugerir_prazo("10 MG/G CREM DERM CT BG X 20 G")["dias"], 90)
        self.assertIsNone(sugerir_prazo("500 MG COM CT X 20")["dias"])
        self.assertEqual(sugerir_prazo("SOL OFT", ultimo=14), {"dias": 14, "tipo": "", "origem": "seu"})

    def test_validade_que_vence_primeiro(self):
        from taverna.estoque.abertura import validade_efetiva
        self.assertEqual(validade_efetiva("2027-06-01", "2026-12-01", 28), ("2026-12-29", "abertura"))
        self.assertEqual(validade_efetiva("2026-12-10", "2026-12-01", 28), ("2026-12-10", "caixa"))
        self.assertEqual(validade_efetiva(None, "2026-12-01", 28), ("2026-12-29", "abertura"))
        self.assertEqual(validade_efetiva("2027-01-01"), ("2027-01-01", "caixa"))

    def test_abrir_muda_o_status(self):
        id_ = self.e.adicionar("Colírio", "Remédios", 1, "frasco", "botica", dias(400),
                               "5 MG/ML SOL OFT CT FR GOT X 5 ML")
        self.assertEqual(self.e.sugestao_abertura(id_)["dias"], 28)
        self.e.abrir(id_, 28, aberto_em=dias(-27))
        item = self.e.itens("botica")[0]
        self.assertTrue(item["pelaAbertura"])
        self.assertEqual(item["status"], "vencendo")
        self.assertEqual(item["validadeCaixa"], dias(400))
        self.assertEqual(item["abertoEm"], dias(-27))
        self.e.abrir(id_, 28, aberto_em=dias(-40))
        self.assertEqual(self.e.itens("botica")[0]["status"], "vencido")
        self.assertEqual(len(self.e.alertas()[0]), 1)

    def test_prazo_fica_guardado_no_item(self):
        a = self.e.adicionar("Colírio", "Remédios", 1, "frasco", "botica", dias(400))
        self.e.abrir(a, 15)
        b = self.e.adicionar("Colírio", "Remédios", 1, "frasco", "botica", dias(500))
        self.assertEqual(self.e.sugestao_abertura(b), {"dias": 15, "tipo": "", "origem": "seu"})

    def test_desfazer_abertura(self):
        id_ = self.e.adicionar("Xarope", "Remédios", 1, "frasco", "botica", dias(400))
        self.e.abrir(id_, 30, aberto_em=dias(-60))
        self.e.desfazer_abertura(id_)
        item = self.e.itens("botica")[0]
        self.assertEqual((item["status"], item["abertoEm"], item["pelaAbertura"]), ("ok", "", False))

    def test_prazo_invalido(self):
        id_ = self.e.adicionar("Xarope", "Remédios", 1, "frasco", "botica", None)
        for ruim in ("", "0", "abc", 5000):
            with self.assertRaises(ValueError):
                self.e.abrir(id_, ruim)

    def test_aberto_sem_data_da_caixa_sai_do_conferir(self):
        id_ = self.e.adicionar("Xarope", "Remédios", 1, "frasco", "botica", None)
        self.e.abrir(id_, 30)
        self.assertEqual(self.e.itens("botica")[0]["status"], "ok")

    def test_ordem_pela_validade_que_vale(self):
        a = self.e.adicionar("A colírio", "Remédios", 1, "frasco", "botica", dias(400))
        self.e.adicionar("B comprimido", "Remédios", 1, "caixa", "botica", dias(100))
        self.e.abrir(a, 10)
        self.assertEqual([i["nome"] for i in self.e.itens("botica")], ["A colírio", "B comprimido"])


class TestEtiquetas(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()
        self.c = self.e.catalogo

    def tearDown(self):
        base.fechar_tudo()

    def test_separar(self):
        from taverna.itens.etiquetas import separar
        self.assertEqual(separar(" dor de  cabeça, febre; Febre,, "), ["dor de cabeça", "febre"])
        self.assertEqual(len(separar(",".join(str(i) for i in range(50)))), 20)

    def test_etiquetas_no_item_valem_pra_todas_as_caixas(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", dias(100))
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", dias(300))
        self.e.guardar_etiquetas("Dipirona", "dor de cabeça, febre")
        self.assertEqual([i["etiquetas"] for i in self.e.itens("botica")], [["dor de cabeça", "febre"]] * 2)
        self.assertEqual(self.c.obter(self.c.achar("Dipirona"))["etiquetas"], ["dor de cabeça", "febre"])

    def test_busca_por_sintoma(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", dias(100))
        self.e.adicionar("Dramin", "Remédios", 1, "caixa", "botica", dias(100))
        self.e.adicionar("Soro", "Remédios", 1, "frasco", "botica", dias(100))
        self.e.guardar_etiquetas("Dipirona", "dor de cabeça, febre")
        self.e.guardar_etiquetas("Dramin", "enjoo")
        nomes = lambda s: [i["nome"] for i in self.e.listar("botica", sintoma=s)["itens"]]
        self.assertEqual(nomes("cabeca"), ["Dipirona"])
        self.assertEqual(nomes("ENJÔO"), ["Dramin"])  # ignora acento e maiúscula
        self.assertEqual(nomes("enjoo"), ["Dramin"])
        self.assertEqual(nomes(""), ["Dipirona", "Dramin", "Soro"])
        self.assertEqual(self.e.listar("botica", sintoma="febre")["contagem"]["total"], 1)

    def test_etiquetas_usadas(self):
        a = self.c.resolver("Dipirona", local="botica")
        b = self.c.resolver("Paracetamol", local="botica")
        self.c.definir_etiquetas(a, "febre, dor de cabeça")
        self.c.definir_etiquetas(b, ["Febre"])
        self.assertEqual(self.c.etiquetas_usadas()[0].lower(), "febre")
        self.assertEqual(self.c.etiquetas_usadas("cab"), ["dor de cabeça"])

    def test_juntar_soma_etiquetas_sem_repetir(self):
        a = self.c.resolver("Dipirona", local="botica")
        b = self.c.resolver("Novalgina", local="botica")
        self.c.definir_etiquetas(a, "febre")
        self.c.definir_etiquetas(b, "Febre, dor")
        self.c.juntar(a, b, a, a)
        self.assertEqual(sorted(e.lower() for e in self.c.etiquetas(a)), ["dor", "febre"])

    def test_apagar_item_leva_as_etiquetas(self):
        a = self.c.resolver("Dipirona", local="botica")
        self.c.definir_etiquetas(a, "febre")
        self.c.apagar(a)
        self.assertEqual(self.c.con.execute("SELECT COUNT(*) FROM catalogo_etiquetas").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
