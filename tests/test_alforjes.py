"""Alforjes (B-21): kits de viagem com remédios da botica."""
import unittest
from datetime import date, timedelta

from tests import base
from taverna.alforjes import Alforjes


def dias(n):
    return (date.today() + timedelta(days=n)).isoformat()


class TestAlforjes(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()
        self.a = Alforjes(self.e.catalogo)  # Catalogo tem .con, igual ao banco

    def tearDown(self):
        base.fechar_tudo()

    def botica(self):
        return {i["nome"]: i["quantidade"] for i in self.e.itens("botica")}

    def test_criar_valida_nome_e_datas(self):
        with self.assertRaises(ValueError):
            self.a.criar("  ")
        with self.assertRaises(ValueError):
            self.a.criar("SC", dias(5), dias(1))
        with self.assertRaises(ValueError):
            self.a.criar("SC", "31/12", None)
        k = self.a.criar("Viagem pra SC", dias(1), dias(6))
        self.assertEqual(self.a.obter(k)["nome"], "Viagem pra SC")

    def test_colocar_tira_da_botica_e_devolver_poe_de_volta(self):
        dip = self.e.adicionar("Dipirona", "Remédios", 3, "cartela", "botica", dias(300), "1 G COM X 10")
        k = self.a.criar("SC", dias(1), dias(6))
        self.a.colocar(k, dip, 1)
        self.assertEqual(self.botica(), {"Dipirona": 2})
        self.a.colocar(k, dip, 1)
        kit = self.a.obter(k)
        self.assertEqual(len(kit["itens"]), 1)  # mesma caixa junta
        self.assertEqual(kit["itens"][0]["quantidade"], 2)
        self.a.devolver(kit["itens"][0]["id"], 1)
        self.assertEqual(self.botica(), {"Dipirona": 2})
        self.assertEqual(len(self.e.itens("botica")), 1)  # voltou pra mesma caixa

    def test_colocar_tudo_e_desmontar(self):
        dip = self.e.adicionar("Dipirona", "Remédios", 2, "cartela", "botica", dias(300))
        col = self.e.adicionar("Colírio", "Remédios", 1, "frasco", "botica", dias(300))
        self.e.abrir(col, 28, dias(-3))
        k = self.a.criar("SC", dias(1), dias(6))
        self.a.colocar(k, dip)
        self.a.colocar(k, col)
        self.assertEqual(self.botica(), {})
        self.a.desmontar(k)
        self.assertEqual(self.botica(), {"Dipirona": 2, "Colírio": 1})
        colirio = [i for i in self.e.itens("botica") if i["nome"] == "Colírio"][0]
        self.assertEqual(colirio["abertoEm"], dias(-3))  # volta do jeito que saiu
        self.assertEqual(self.a.listar(), [])

    def test_quantidade_invalida(self):
        dip = self.e.adicionar("Dipirona", "Remédios", 1, "cartela", "botica", dias(300))
        k = self.a.criar("SC")
        for ruim in (0, 2, -1):
            with self.assertRaises(ValueError):
                self.a.colocar(k, dip, ruim)
        arroz = self.e.adicionar("Arroz", "Grãos e massas", 1, "pacote", "despensa", None)
        with self.assertRaises(ValueError):
            self.a.colocar(k, arroz)

    def test_aviso_vence_antes_da_volta(self):
        cedo = self.e.adicionar("Soro", "Remédios", 1, "frasco", "botica", dias(4))
        tarde = self.e.adicionar("Dipirona", "Remédios", 1, "cartela", "botica", dias(300))
        no_dia = self.e.adicionar("Dramin", "Remédios", 1, "caixa", "botica", dias(6))
        k = self.a.criar("SC", dias(1), dias(6))
        for e in (cedo, tarde, no_dia):
            self.a.colocar(k, e)
        kit = self.a.obter(k)
        self.assertEqual({i["nome"]: i["venceAntes"] for i in kit["itens"]},
                         {"Soro": True, "Dipirona": False, "Dramin": False})
        self.assertEqual(kit["avisos"], 1)
        self.assertEqual([p["nome"] for p in self.a.pendencias()], ["Soro"])

    def test_viagem_que_ja_acabou_nao_avisa_no_quadro(self):
        soro = self.e.adicionar("Soro", "Remédios", 1, "frasco", "botica", dias(-10))
        k = self.a.criar("Antiga", dias(-20), dias(-15))
        self.a.colocar(k, soro)
        self.assertEqual(self.a.pendencias(), [])

    def test_usar_na_viagem_nao_volta(self):
        dip = self.e.adicionar("Dipirona", "Remédios", 2, "cartela", "botica", dias(300))
        k = self.a.criar("SC")
        self.a.colocar(k, dip)
        item = self.a.obter(k)["itens"][0]
        self.a.usar(item["id"])
        self.a.desmontar(k)
        self.assertEqual(self.botica(), {"Dipirona": 1})

    def test_item_no_alforje_nao_pode_ser_apagado(self):
        dip = self.e.adicionar("Dipirona", "Remédios", 1, "cartela", "botica", dias(300))
        k = self.a.criar("SC")
        self.a.colocar(k, dip)
        with self.assertRaises(ValueError):
            self.e.catalogo.apagar(self.e.catalogo.achar("Dipirona"))


if __name__ == "__main__":
    unittest.main()
