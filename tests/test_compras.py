"""B-02: "sempre ter em casa" e a lista de compras simples."""
import unittest

from taverna.compras import Compras
from taverna.compras.medidas import converter, somar
from tests import base


class TestMedidas(unittest.TestCase):
    def test_converter(self):
        self.assertEqual(converter(1, "L", "ml"), 1000)
        self.assertEqual(converter(500, "g", "kg"), 0.5)
        self.assertEqual(converter(3, "un", "un"), 3)
        self.assertIsNone(converter(1, "un", "caixa"))
        self.assertIsNone(converter(1, "kg", "L"))

    def test_somar_ignora_o_que_nao_converte(self):
        self.assertEqual(somar([(1, "L"), (500, "ml"), (2, "un")], "L"), 1.5)


class TestCompras(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()
        self.c = base.compras_de(self.e)

    def tearDown(self):
        base.fechar_tudo()

    def _nomes(self):
        return [i["nome"] for i in self.c.listar()["itens"]]

    def test_abaixo_do_minimo_soma_os_locais(self):
        self.e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", None)
        self.e.adicionar("Leite", "Bebidas", 1, "L", "despensa", None)
        leite = self.e.catalogo.achar("Leite")
        self.c.definir_minimo(leite, "3", "L")
        itens = self.c.listar()["itens"]
        self.assertEqual(len(itens), 1)
        self.assertTrue(itens[0]["automatico"])
        self.assertEqual(itens[0]["quantidade"], 1)  # falta 1 L
        self.assertIn("tem 2 de 3", itens[0]["texto"])
        self.e.adicionar("Leite", "Laticínios", 1000, "ml", "geladeira", None)  # 1000 ml conta como 1 L
        self.assertEqual(self._nomes(), [])

    def test_vencido_nao_conta(self):
        self.e.adicionar("Leite", "Laticínios", 2, "L", "geladeira", "2020-01-01")
        self.e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", "2099-01-01")
        leite = self.e.catalogo.achar("Leite")
        self.c.definir_minimo(leite, 2, "L")
        item = self.c.listar()["itens"][0]
        self.assertEqual(item["texto"], "tem 1 de 2 L")
        self.assertEqual(item["quantidade"], 1)
        self.assertEqual(self.c.situacao(leite)["texto"], "tem 1 de 2 L (fora 2 L vencido, que não conta)")
        self.e.mudar_quantidade(self.e.itens("geladeira")[1]["id"], -1)  # acaba o bom: só sobra o vencido
        self.assertEqual(self.c.listar()["itens"][0]["texto"], "só tem vencido · mínimo 2 L")

    def test_acabou(self):
        ovo = self.e.adicionar("Ovos", "Outros", 2, "un", "geladeira", None)
        self.c.definir_minimo(self.e.catalogo.achar("Ovos"), "1", "un")
        self.assertEqual(self._nomes(), [])
        self.e.mudar_quantidade(ovo, -2)
        item = self.c.listar()["itens"][0]
        self.assertTrue(item["acabou"])
        self.assertTrue(item["texto"].startswith("acabou"))
        self.assertEqual(item["local"], "geladeira")  # guardar volta pro lugar de sempre

    def test_item_sem_nada_em_casa_entra(self):
        item = self.e.catalogo.resolver("Café", local="despensa", unidade="pacote")
        self.c.definir_minimo(item, 1, "pacote")
        self.assertEqual(self._nomes(), ["Café"])

    def test_desligar_minimo(self):
        item = self.e.catalogo.resolver("Café")
        self.c.definir_minimo(item, 1, "pacote")
        self.c.definir_minimo(item, "", "")
        self.assertEqual(self._nomes(), [])
        self.assertFalse(self.c.situacao(item)["ligado"])

    def test_minimo_invalido(self):
        item = self.e.catalogo.resolver("Café")
        with self.assertRaises(ValueError):
            self.c.definir_minimo(item, "-1", "un")
        with self.assertRaises(ValueError):
            self.c.definir_minimo(item, "2", "")

    def test_situacao(self):
        self.e.adicionar("Arroz", "Grãos e massas", 500, "g", "despensa", None)
        arroz = self.e.catalogo.achar("Arroz")
        self.c.definir_minimo(arroz, "2", "kg")
        s = self.c.situacao(arroz)
        self.assertTrue(s["ligado"])
        self.assertEqual(s["tem"], 0.5)
        self.assertEqual(s["falta"], 1.5)
        self.assertEqual(s["texto"], "tem 0,5 de 2 kg")
        self.assertEqual(self.e.catalogo.obter(arroz)["minimo"], 2)

    def test_manual_entra_e_retirar_tira(self):
        item = self.c.adicionar("Fermento", "2", "pacote")
        itens = self.c.listar()["itens"]
        self.assertEqual(itens[0]["nome"], "Fermento")
        self.assertFalse(itens[0]["automatico"])
        self.assertEqual(itens[0]["texto"], "2 pacotes")
        self.assertTrue(self.e.catalogo.existe("Fermento"))  # item novo entra na lista central
        self.c.retirar(item)
        self.assertEqual(self._nomes(), [])

    def test_manual_sai_ao_guardar_no_estoque(self):
        self.c.adicionar("Fermento")
        self.e.adicionar("fermentos", "Outros", 1, "pacote", "despensa", None)  # mesmo item (plural)
        self.assertEqual(self._nomes(), [])

    def test_nao_repete(self):
        self.c.adicionar("Fermento")
        with self.assertRaises(ValueError):
            self.c.adicionar("fermento")
        cafe = self.e.catalogo.resolver("Café")
        self.c.definir_minimo(cafe, 1, "pacote")
        with self.assertRaises(ValueError):
            self.c.adicionar("Café")  # já está pelo mínimo

    def test_manual_que_fica_abaixo_do_minimo_aparece_uma_vez(self):
        item = self.c.adicionar("Café")
        self.c.definir_minimo(item, 1, "pacote")
        itens = self.c.listar()["itens"]
        self.assertEqual(len(itens), 1)
        self.assertTrue(itens[0]["automatico"])

    def test_juntar_leva_minimo_e_lista(self):
        a = self.e.catalogo.resolver("Café")
        b = self.e.catalogo.resolver("Café em pó")
        self.c.definir_minimo(b, 2, "pacote")
        self.c.adicionar("Café")
        self.e.catalogo.juntar(a, b, a, a)
        self.assertEqual(self.e.catalogo.obter(a)["minimo"], 2)
        self.assertEqual(self._nomes(), ["Café"])

    def test_item_em_lista_aberta_nao_pode_ser_apagado(self):
        # listas salvas: item numa lista aberta conta como uso (antes, apagar tirava da lista)
        item = self.c.adicionar("Fermento")
        with self.assertRaises(ValueError):
            self.e.catalogo.apagar(item)
        self.c.retirar(item)
        self.e.catalogo.apagar(item)
        self.assertEqual(self._nomes(), [])
