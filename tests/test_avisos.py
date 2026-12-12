import unittest
from datetime import date, timedelta

from tests.base import estoque_vazio, fechar_tudo
from taverna.avisos import montar_mensagem


class TestAvisos(unittest.TestCase):
    def test_nada_pra_avisar(self):
        self.assertIsNone(montar_mensagem(estoque_vazio()))

    def test_mensagem(self):
        e = estoque_vazio()
        e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", (date.today() - timedelta(days=1)).isoformat())
        titulo, corpo = montar_mensagem(e)
        self.assertEqual(titulo, "Taverna UP: 1 vencido")
        self.assertIn("Leite (Geladeira mágica): venceu ontem", corpo)


def tearDownModule():
    fechar_tudo()


if __name__ == "__main__":
    unittest.main()
