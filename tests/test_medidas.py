import unittest

from tests.base import RAIZ  # noqa: F401
from taverna.receitas import medidas
from taverna.receitas.traducao import traduzir


class TestConverter(unittest.TestCase):
    def casos(self, tipo, pares):
        for medida, esperado in pares:
            with self.subTest(medida=medida):
                self.assertEqual(medidas.converter(medida, tipo), esperado)

    def test_drinks(self):
        self.casos("drink", [
            ("1 1/2 oz", (45.0, "ml")), ("½ oz", (15.0, "ml")), ("2-3 oz", (75.0, "ml")), ("3 cl", (30.0, "ml")),
            ("1 shot", (45.0, "ml")), ("Juice of 1", (1.0, "un (só o suco)")), ("2 dashes", (2.0, "pingo")),
            ("Top up", (None, "completar")), ("Garnish with", (None, "pra decorar")), ("1 wedge", (1.0, "gomo")),
            ("2-4", (3.0, "un")), ("", (None, "")),
        ])

    def test_comidas(self):
        self.casos("comida", [
            ("1 pound", (455.0, "g")), ("8 oz", (225.0, "g")), ("175g", (175.0, "g")), ("1kg", (1.0, "kg")),
            ("1/4 cup", (0.25, "xícara")), ("2 tbs", (2.0, "colher (sopa)")), ("1/2 teaspoon", (0.5, "colher (chá)")),
            ("3 cloves", (3.0, "dente")), ("1 tin", (1.0, "lata")), ("6 leaves", (6.0, "folha")),
            ("sprinkling", (None, "a gosto")), ("Pinch", (1.0, "pitada")), ("1 large", (1.0, "un")),
        ])

    def test_desconhecida_fica_como_veio(self):
        self.assertEqual(medidas.converter("2 blobs", "comida"), (2.0, "blobs"))


class TestTexto(unittest.TestCase):
    def test_texto(self):
        self.assertEqual(medidas.texto(45, "ml"), "45 ml")
        self.assertEqual(medidas.texto(2, "xícara"), "2 xícaras")
        self.assertEqual(medidas.texto(0.5, "xícara"), "1/2 xícara")
        self.assertEqual(medidas.texto(1.5, "colher (sopa)"), "1 1/2 colheres (sopa)")
        self.assertEqual(medidas.texto(None, "a gosto"), "a gosto")

    def test_ler_quantidade(self):
        self.assertEqual([medidas.ler_quantidade(x) for x in ["2", "2,5", "1/2", "1 1/2", "", None]],
                         [2.0, 2.5, 0.5, 1.5, None, None])
        with self.assertRaises(ValueError):
            medidas.ler_quantidade("muito")

    def test_editavel_volta_igual(self):
        for q, u in [(0.5, "xícara"), (2.5, "ml"), (1.5, "colher (chá)"), (60, "ml")]:
            self.assertEqual(medidas.ler_quantidade(medidas.editavel(q, u)), q)


class TestTraducao(unittest.TestCase):
    def test_conhecidos(self):
        self.assertEqual(traduzir("Light rum"), "Rum branco")
        self.assertEqual(traduzir("lime"), "Limão")
        self.assertEqual(traduzir("Basil Leaves"), "Folhas de manjericão")
        self.assertEqual(traduzir("Strawberries"), "Morangos")

    def test_desconhecido_fica_em_ingles(self):
        self.assertEqual(traduzir("Dragon fruit liqueur"), "Dragon fruit liqueur")


if __name__ == "__main__":
    unittest.main()
