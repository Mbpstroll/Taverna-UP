import unittest
from datetime import date, timedelta

from tests.base import estoque_vazio, fechar_tudo
from taverna.estoque import formatar


def dia(n):
    return (date.today() + timedelta(days=n)).isoformat()


class TestEstoque(unittest.TestCase):
    def setUp(self):
        self.e = estoque_vazio()
        self.e.adicionar("Leite", "Laticínios", 2, "L", "geladeira", dia(-1))
        self.e.adicionar("Iogurte", "Laticínios", 4, "un", "geladeira", dia(2))
        self.e.adicionar("Queijo", "Laticínios", 1, "un", "geladeira", dia(30))
        self.e.adicionar("Sal", "Temperos", 1, "kg", "despensa", None)

    def test_ordem(self):
        nomes = [i["nome"] for i in self.e.itens("geladeira")]
        self.assertEqual(nomes, ["Leite", "Iogurte", "Queijo"])

    def test_listar_filtro_e_contagem(self):
        r = self.e.listar("geladeira", "vencido")
        self.assertEqual([i["nome"] for i in r["itens"]], ["Leite"])
        self.assertEqual(r["contagem"], {"total": 3, "vencido": 1, "vencendo": 1, "ok": 1, "conferir": 0})

    def test_sem_validade_conta_como_ok(self):
        r = self.e.listar("despensa", "ok")
        self.assertEqual([i["nome"] for i in r["itens"]], ["Sal"])

    def test_busca_sem_acento(self):
        self.e.adicionar("Açúcar", "Outros", 1, "kg", "despensa", None)
        r = self.e.listar("despensa", "todos", "acucar")
        self.assertEqual([i["nome"] for i in r["itens"]], ["Açúcar"])

    def test_estados_cenario(self):
        est = self.e.estados_cenario()
        self.assertEqual(est["geladeira"], {"status": "vencido", "contagem": 1})
        self.assertEqual(est["despensa"]["status"], "ok")
        self.assertEqual(est["quadro"], {"status": "vencido", "contagem": 2})

    def test_quantidade_nao_fica_negativa(self):
        item = self.e.itens("despensa")[0]
        self.assertEqual(self.e.mudar_quantidade(item["id"], -5), 0)

    def test_editar_muda_de_local(self):
        item = self.e.itens("despensa")[0]
        self.e.editar(item["id"], "Sal", "Temperos", 1, "kg", "geladeira", None)
        self.assertEqual(self.e.itens("despensa"), [])

    def test_validacao(self):
        with self.assertRaises(ValueError):
            self.e.adicionar("  ", "Outros", 1, "un", "geladeira", None)
        with self.assertRaises(ValueError):
            self.e.adicionar("X", "Outros", 1, "un", "porão", None)

    def test_remover(self):
        item = self.e.itens("despensa")[0]
        self.e.remover(item["id"])
        self.assertEqual(self.e.itens("despensa"), [])


class TestSugestoes(unittest.TestCase):
    def setUp(self):
        self.e = estoque_vazio()

    def test_iniciais_sem_acento(self):
        self.assertEqual(self.e.catalogo.sugestoes("acu")[0]["nome"], "Açúcar")

    def test_palavra_do_meio(self):
        self.assertIn("Milho em lata", [s["nome"] for s in self.e.catalogo.sugestoes("lata")])

    def test_aprende_com_cadastro(self):
        self.e.adicionar("Kombucha", "Bebidas", 1, "garrafa", "geladeira", None)
        s = self.e.catalogo.sugestoes("komb")[0]
        self.assertEqual((s["nome"], s["categoria"], s["unidade"]), ("Kombucha", "Bebidas", "garrafa"))


class TestFormatar(unittest.TestCase):
    def test_numero(self):
        self.assertEqual(formatar.numero(2.0), "2")
        self.assertEqual(formatar.numero(2.5), "2,5")

    def test_quantidade(self):
        self.assertEqual(formatar.quantidade(6, "lata"), "6 latas")
        self.assertEqual(formatar.quantidade(1, "lata"), "1 lata")
        self.assertEqual(formatar.quantidade(2, "kg"), "2 kg")

    def test_ler_numero(self):
        self.assertEqual(formatar.ler_numero("2,5"), 2.5)
        self.assertIsNone(formatar.ler_numero("abc"))


def tearDownModule():
    fechar_tudo()


if __name__ == "__main__":
    unittest.main()
