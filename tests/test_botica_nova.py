"""Botica (B-20 a B-22): remédio sem data, foto da cartela."""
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

    def test_fora_da_botica_sem_data_continua_ok(self):
        self.e.adicionar("Arroz", "Grãos e massas", 1, "pacote", "despensa", None)
        self.assertEqual(self.e.itens("despensa")[0]["status"], "sem")
        self.assertEqual(self.e.listar("despensa")["contagem"]["ok"], 1)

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


if __name__ == "__main__":
    unittest.main()
