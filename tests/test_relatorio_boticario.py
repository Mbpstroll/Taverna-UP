"""Relatório do boticário (B-24): o que vence até o fim do mês seguinte e o que está parado."""
import unittest
from datetime import date

from taverna.estoque import relatorio
from taverna.estoque.relatorio import fim_do_mes_seguinte, menos_meses, texto_parado
from tests import base

HOJE = date(2027, 1, 3)


class TestDatas(unittest.TestCase):
    def test_fim_do_mes_seguinte(self):
        self.assertEqual(fim_do_mes_seguinte(date(2027, 1, 3)), date(2027, 2, 28))
        self.assertEqual(fim_do_mes_seguinte(date(2026, 12, 1)), date(2027, 1, 31))
        self.assertEqual(fim_do_mes_seguinte(date(2028, 1, 5)), date(2028, 2, 29))

    def test_menos_meses(self):
        self.assertEqual(menos_meses(date(2027, 1, 3), 6), date(2026, 7, 3))
        self.assertEqual(menos_meses(date(2027, 8, 31), 6), date(2027, 2, 28))

    def test_texto_parado(self):
        self.assertEqual(texto_parado(date(2026, 6, 3), HOJE), "parado há 7 meses")
        self.assertEqual(texto_parado(date(2026, 1, 3), HOJE), "parado há 1 ano")
        self.assertEqual(texto_parado(date(2024, 1, 3), HOJE), "parado há 3 anos")


class TestRelatorio(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()

    def tearDown(self):
        base.fechar_tudo()

    def _parado(self, item_id, quando):
        self.e.con.execute("UPDATE itens SET atualizado_em=? WHERE id=?", (quando, item_id))

    def test_vencem_ate_o_fim_do_mes_seguinte(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2027-01-20")    # ainda neste mês
        self.e.adicionar("Loratadina", "Remédios", 1, "caixa", "botica", "2027-02-28")  # último dia do mês seguinte
        self.e.adicionar("Ibuprofeno", "Remédios", 1, "caixa", "botica", "2027-03-01")  # depois
        self.e.adicionar("Omeprazol", "Remédios", 1, "caixa", "botica", "2027-01-05")   # já está em "vencendo"
        self.e.adicionar("Buscopan", "Remédios", 1, "caixa", "botica", "2026-12-01")    # já está em "vencidos"
        self.e.adicionar("Dorflex", "Remédios", 1, "caixa", "botica", None)              # sem data: "conferir"
        self.e.adicionar("Leite", "Laticínios", 1, "un", "geladeira", "2027-01-20")     # fora da botica
        r = self.e.relatorio_boticario(HOJE)
        self.assertEqual([i["nome"] for i in r["vencem"]], ["Dipirona", "Loratadina"])
        self.assertEqual(r["mes"], "janeiro")
        self.assertEqual(r["mesSeguinte"], "fevereiro")

    def test_parados_ha_6_meses(self):
        velho = self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2028-01-01")
        bem_velho = self.e.adicionar("Dorflex", "Remédios", 1, "caixa", "botica", None)
        novo = self.e.adicionar("Loratadina", "Remédios", 1, "caixa", "botica", "2028-01-01")
        self._parado(velho, "2026-07-03T10:00:00")
        self._parado(bem_velho, "2025-11-01T10:00:00")
        self._parado(novo, "2026-07-04T10:00:00")  # ainda não fez 6 meses
        r = self.e.relatorio_boticario(HOJE)
        self.assertEqual([i["nome"] for i in r["parados"]], ["Dorflex", "Dipirona"])  # mais antigo primeiro
        self.assertEqual(r["parados"][0]["prazo"], "parado há 1 ano")

    def test_mexer_tira_dos_parados(self):
        velho = self.e.adicionar("Dipirona", "Remédios", 2, "caixa", "botica", "2028-01-01")
        self._parado(velho, "2025-01-01T10:00:00")
        self.e.mudar_quantidade(velho, -1)
        self.assertEqual(self.e.relatorio_boticario(date.today())["parados"], [])

    def test_alforje_fica_de_fora(self):
        from taverna.alforjes import Alforjes
        item = self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2027-01-20")
        al = Alforjes(base._abertos[-1])
        al.colocar(al.criar("Viagem"), item)
        self.assertEqual(self.e.relatorio_boticario(HOJE)["vencem"], [])

    def test_so_nos_primeiros_7_dias(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2027-02-10")
        self.assertTrue(self.e.relatorio_boticario(date(2027, 1, 1))["mostrar"])
        self.assertTrue(self.e.relatorio_boticario(date(2027, 1, 7))["mostrar"])
        self.assertFalse(self.e.relatorio_boticario(date(2027, 1, 8))["mostrar"])

    def test_visto_esconde_ate_o_mes_seguinte(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2027-03-10")
        self.e.marcar_relatorio_visto(date(2027, 1, 2))
        self.assertFalse(self.e.relatorio_boticario(date(2027, 1, 3))["mostrar"])
        self.assertTrue(self.e.relatorio_boticario(date(2027, 2, 1))["mostrar"])

    def test_sem_nada_nao_aparece(self):
        self.e.adicionar("Dipirona", "Remédios", 1, "caixa", "botica", "2028-01-01")
        self.assertFalse(self.e.relatorio_boticario(HOJE)["mostrar"])

    def test_hoje_pode_ser_trocado(self):
        self.assertEqual(relatorio.hoje_(), date.today())


if __name__ == "__main__":
    unittest.main()
