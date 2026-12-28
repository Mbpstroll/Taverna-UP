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

    def test_sem_validade_fica_pra_conferir(self):
        # v0.3.1: sem data = "? conferir a data" em todos os locais, até marcar "não tem validade"
        r = self.e.listar("despensa", "conferir")
        self.assertEqual([i["nome"] for i in r["itens"]], ["Sal"])
        self.e.marcar_sem_validade(r["itens"][0]["id"])
        self.assertEqual([i["nome"] for i in self.e.listar("despensa", "ok")["itens"]], ["Sal"])

    def test_comprei_guarda_direto_sem_validade(self):
        from tests.base import compras_de
        c = compras_de(self.e)
        leite = self.e.catalogo.resolver("Leite", categoria="Laticínios", local="geladeira", unidade="L")
        c.definir_minimo(leite, 2, "L")
        falta = [i for i in c.listar()["itens"] if i["nome"] == "Leite"][0]
        nova = self.e.comprei(leite, falta["quantidade"], falta["unidade"], falta["local"])
        item = [i for i in self.e.itens("geladeira") if i["id"] == nova][0]
        self.assertEqual((item["quantidade"], item["unidade"], item["categoria"]), (2, "L", "Laticínios"))
        self.assertEqual(item["status"], "conferir")
        self.assertNotIn("Leite", [i["nome"] for i in c.listar()["itens"]])

    def test_comprei_a_mao_sem_quantidade(self):
        from tests.base import compras_de
        c = compras_de(self.e)
        fermento = c.adicionar("Fermento")
        self.e.comprei(fermento, 0, "", "despensa")
        item = [i for i in self.e.itens("despensa") if i["nome"] == "Fermento"][0]
        self.assertEqual((item["quantidade"], item["unidade"], item["categoria"]), (1, "un", "Outros"))
        self.assertEqual(c.listar()["itens"], [])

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
        self.assertEqual(formatar.numero(0.955), "0,955")  # editar o item não pode arredondar 5 ml
        self.assertEqual(formatar.numero(-1e-12), "0")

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


class TestBuscaRapida(unittest.TestCase):
    """B-04: Ctrl+K acha item em qualquer local."""

    def setUp(self):
        self.e = estoque_vazio()
        self.e.adicionar("Leite condensado", "Doces e lanches", 1, "lata", "despensa", "2027-05-01")
        self.e.adicionar("Leite", "Laticínios", 2, "L", "geladeira", "2027-01-10")
        self.e.adicionar("Pão de leite", "Outros", 1, "pacote", "despensa", None)
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2028-01-01")
        self.e.con.execute("UPDATE catalogo SET principio_ativo='Dipirona Monoidratada' WHERE nome='Dipirona'")
        self.e.adicionar("Novalgina", "Remédios", 1, "caixa", "botica", "2028-01-01")
        self.e.con.execute("UPDATE catalogo SET principio_ativo='Dipirona Monoidratada' WHERE nome='Novalgina'")

    def tearDown(self):
        fechar_tudo()

    def _nomes(self, texto):
        return [i["nome"] for i in self.e.busca_rapida(texto)]

    def test_comeca_antes_de_contem(self):
        # os dois que começam com "leite" (o que vence antes primeiro), depois o que só tem a palavra
        self.assertEqual(self._nomes("leite"), ["Leite", "Leite condensado", "Pão de leite"])

    def test_sem_acento_e_todos_os_locais(self):
        r = self.e.busca_rapida("PAO")
        self.assertEqual([(i["nome"], i["local"]) for i in r], [("Pão de leite", "despensa")])

    def test_principio_ativo_depois_do_nome(self):
        self.assertEqual(self._nomes("dipirona"), ["Dipirona", "Novalgina"])

    def test_vazio_nao_acha_nada(self):
        self.assertEqual(self._nomes("   "), [])
        self.assertEqual(self._nomes("xyz"), [])
