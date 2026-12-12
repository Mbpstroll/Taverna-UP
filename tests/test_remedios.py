"""Filtro da planilha da CMED pro catálogo de remédios."""
import csv
import os
import sqlite3
import tempfile
import unittest

from tests import base  # noqa: F401  (ajusta o caminho)
from taverna.remedios import arquivo, cmed

CABECALHO = ["SUBSTÂNCIA", "CNPJ", "LABORATÓRIO", "REGISTRO", "EAN 1", "PRODUTO",
             "APRESENTAÇÃO", "CLASSE TERAPÊUTICA", "TIPO DE PRODUTO (STATUS DO PRODUTO)",
             "PF 0%", "PMC 0%", "RESTRIÇÃO HOSPITALAR", "COMERCIALIZAÇÃO 2025", "TARJA"]


def linha(subst, produto, apres, tipo="Genérico", hosp="Não", comerc="Sim"):
    return [subst, "00.000.000/0001-00", "LAB", "1000", "789", produto, apres, "N02",
            tipo, "10,00", "13,00", hosp, comerc, "Venda Livre"]


PLANILHA = [
    ["LISTA DE PREÇOS DE MEDICAMENTOS"],
    ["Aviso da CMED que vem antes da tabela"],
    [],
    CABECALHO,
    linha("DIPIRONA MONOIDRATADA", "NOVALGINA", "500 MG COM CT BL X 10", "Novo"),
    linha("DIPIRONA MONOIDRATADA", "NOVALGINA", "500 MG COM CT BL X 10", "Novo"),  # repetida
    linha("DIPIRONA MONOIDRATADA", "DIPIRONA MONOIDRATADA", "1 G COM CT X 10"),
    linha("PARACETAMOL;CAFEÍNA", "TYLENOL DC", "500 MG + 65 MG COM X 20", "Similar"),
    linha("CEFTRIAXONA", "CEFTRIAXONA", "1 G PO SOL INJ", hosp="Sim"),  # hospitalar
    linha("ASPIRINA", "SUMIDO", "100 MG", comerc="Não"),  # não comercializado
    linha("", "", ""),
]


class TestFiltro(unittest.TestCase):
    def test_acha_cabecalho_depois_dos_avisos(self):
        i, mapa = cmed.achar_cabecalho(PLANILHA)
        self.assertEqual(i, 3)
        self.assertEqual(mapa["nome"], 5)
        self.assertEqual(mapa["hospitalar"], 11)

    def test_planilha_errada(self):
        with self.assertRaises(cmed.PlanilhaInvalida):
            cmed.achar_cabecalho([["A", "B"], [1, 2]])

    def test_filtra_hospitalar_nao_comercializado_e_repetido(self):
        r = cmed.filtrar(PLANILHA)
        self.assertEqual([x["nome"] for x in r], ["Dipirona Monoidratada", "Novalgina", "Tylenol Dc"])

    def test_campos(self):
        r = {x["nome"]: x for x in cmed.filtrar(PLANILHA)}
        self.assertEqual(r["Novalgina"]["principio_ativo"], "Dipirona Monoidratada")
        self.assertEqual(r["Novalgina"]["tipo"], "Novo")
        self.assertEqual(r["Tylenol Dc"]["principio_ativo"], "Paracetamol + Cafeína")
        self.assertEqual(r["Novalgina"]["apresentacao"], "500 MG COM CT BL X 10")
        self.assertNotIn("pf", r["Novalgina"])

    def test_capitalizar(self):
        self.assertEqual(cmed.capitalizar("ÓLEO DE  RÍCINO"), "Óleo de Rícino")
        self.assertEqual(cmed.capitalizar("ÁCIDO ACETILSALICÍLICO"), "Ácido Acetilsalicílico")

    def test_mesmo_nome_com_apresentacoes_diferentes_fica(self):
        p = PLANILHA[:4] + [linha("X", "REMEDIO", "10 MG"), linha("X", "remédio", "20 MG")]
        self.assertEqual(len(cmed.filtrar(p)), 2)


class TestArquivos(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()

    def test_le_csv_com_ponto_e_virgula_em_latin1(self):
        caminho = os.path.join(self.pasta, "cmed.csv")
        with open(caminho, "w", encoding="latin-1", newline="") as f:
            csv.writer(f, delimiter=";").writerows(PLANILHA)
        self.assertEqual(len(cmed.filtrar(cmed.ler_planilha(caminho))), 3)

    def test_le_xlsx(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("sem openpyxl")
        caminho = os.path.join(self.pasta, "cmed.xlsx")
        livro = openpyxl.Workbook()
        for l in PLANILHA:
            livro.active.append(l)
        livro.save(caminho)
        self.assertEqual(len(cmed.filtrar(cmed.ler_planilha(caminho))), 3)

    def test_xlsx_com_aba_de_explicacoes_antes(self):
        """A planilha real da CMED tem a aba 'Cabeçalho' (textos) antes da 'Lista PMC' (dados)."""
        try:
            import openpyxl
        except ImportError:
            self.skipTest("sem openpyxl")
        caminho = os.path.join(self.pasta, "cmed2.xlsx")
        livro = openpyxl.Workbook()
        livro.active.title = "Cabeçalho"
        livro.active.append(["Secretaria Executiva - CMED"])
        livro.active.append(["SUBSTÂNCIA citada num texto, sem as outras colunas"])
        dados = livro.create_sheet("Lista PMC")
        for l in PLANILHA[3:]:
            dados.append(l)
        livro.save(caminho)
        self.assertEqual(len(cmed.filtrar(cmed.ler_planilha(caminho))), 3)

    def test_tipo_vazio_com_traco(self):
        p = PLANILHA[:4] + [linha("X", "REMEDIO", "10 MG", tipo="    -     ")]
        self.assertEqual(cmed.filtrar(p)[0]["tipo"], "")

    def test_xls_antigo_explica_o_que_fazer(self):
        with self.assertRaises(cmed.PlanilhaInvalida) as e:
            cmed.ler_planilha("lista.xls")
        self.assertIn(".xlsx", str(e.exception))

    def test_grava_catalogo(self):
        destino = os.path.join(self.pasta, "remedios", "catalogo.db")
        arquivo.gravar(cmed.filtrar(PLANILHA), destino, "/tmp/lista.xlsx")
        con = sqlite3.connect(destino)
        achados = con.execute(
            "SELECT nome FROM remedios WHERE chave_principio = 'dipirona monoidratada' ORDER BY nome"
        ).fetchall()
        con.close()
        self.assertEqual([a[0] for a in achados], ["Dipirona Monoidratada", "Novalgina"])
        i = arquivo.info(destino)
        self.assertEqual(i["total"], "3")
        self.assertEqual(i["planilha"], "lista.xlsx")
        self.assertIn("CMED", i["fonte"])


if __name__ == "__main__":
    unittest.main()
