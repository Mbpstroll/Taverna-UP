import unittest
from datetime import date

from tests.base import RAIZ  # noqa: F401  (ajusta o caminho)
from taverna.estoque import validade as v

HOJE = date(2026, 12, 12)


class TestLerData(unittest.TestCase):
    def casos(self, pares):
        for texto, esperado in pares:
            with self.subTest(texto=texto):
                self.assertEqual(v.ler_data(texto, HOJE), esperado)

    def test_com_barras(self):
        self.casos([("20/12/2026", "2026-12-20"), ("20/12/26", "2026-12-20"), ("1/1/2027", "2027-01-01")])

    def test_so_numeros(self):
        self.casos([("20122026", "2026-12-20"), ("201226", "2026-12-20"), ("11111970", "1970-11-11")])

    def test_sem_ano(self):
        self.casos([("20/12", "2026-12-20"), ("2012", "2026-12-20"), ("05/01", "2027-01-05")])

    def test_iso(self):
        self.casos([("2027-03-01", "2027-03-01")])

    def test_invalidas(self):
        self.casos([("", ""), ("abc", ""), ("31/02/2027", ""), ("2012202", ""), ("20/12/202", "")])


class TestPrazo(unittest.TestCase):
    def test_status(self):
        self.assertEqual(v.status_validade("2026-12-11", HOJE), ("vencido", -1))
        self.assertEqual(v.status_validade("2026-12-15", HOJE), ("vencendo", 3))
        self.assertEqual(v.status_validade("2026-12-16", HOJE), ("ok", 4))
        self.assertEqual(v.status_validade("", HOJE), ("sem", None))

    def test_texto(self):
        self.assertEqual(v.texto_prazo("vencido", -3), "venceu há 3 dias")
        self.assertEqual(v.texto_prazo("vencido", -1), "venceu ontem")
        self.assertEqual(v.texto_prazo("vencendo", 0), "vence hoje")
        self.assertEqual(v.texto_prazo("vencendo", 1), "vence amanhã")
        self.assertEqual(v.texto_prazo("ok", 90), "vence em 3 meses")
        self.assertEqual(v.texto_prazo("sem", None), "sem validade")


class TestAtalhos(unittest.TestCase):
    def test_atalhos(self):
        self.assertEqual(v.somar_validade("d7", HOJE), "2026-12-19")
        self.assertEqual(v.somar_validade("m1", HOJE), "2027-01-12")
        self.assertEqual(v.somar_validade("a1", HOJE), "2027-12-12")
        self.assertEqual(v.somar_validade("", HOJE), "")

    def test_fim_do_mes(self):
        self.assertEqual(v.somar_validade("m1", date(2027, 1, 31)), "2027-02-28")


if __name__ == "__main__":
    unittest.main()
