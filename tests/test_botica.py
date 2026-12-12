"""Catálogo de remédios ligado à botica: sugestões, princípio ativo (B-23) e apresentação."""
import os
import tempfile
import unittest

from tests import base
from taverna.banco import Banco
from taverna.estoque import Estoque
from taverna.itens import Catalogo
from taverna.remedios import arquivo
from taverna.remedios.consulta import Remedios, juntar_sugestoes, preencher_principios


def r(nome, principio, apresentacao, tipo="Similar"):
    return {"nome": nome, "principio_ativo": principio, "apresentacao": apresentacao, "tipo": tipo}


CATALOGO = [
    r("Novalgina", "Dipirona Monoidratada", "1 G COM CT X 10", "Novo"),
    r("Novalgina", "Dipirona Monoidratada", "500 MG/ML SOL OR CT FR GOT X 20 ML", "Novo"),
    r("Anador", "Dipirona Monoidratada", "500 MG COM X 24"),
    r("Dipirona Monoidratada", "Dipirona Monoidratada", "1 G COM X 10", "Genérico"),
    r("Dorflex", "Citrato de Orfenadrina + Cafeína Anidra + Dipirona Monoidratada", "COM X 36"),
    r("Tylenol", "Paracetamol", "750 MG COM X 20", "Novo"),
    r("Paracetamol", "Paracetamol", "500 MG COM X 20", "Genérico"),
]


def remedios_de_teste():
    caminho = os.path.join(tempfile.mkdtemp(), "catalogo.db")
    arquivo.gravar(CATALOGO, caminho)
    return Remedios(caminho)


class TestConsulta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rem = remedios_de_teste()

    @classmethod
    def tearDownClass(cls):
        cls.rem.fechar()

    def test_um_nome_por_remedio(self):
        nomes = [x["nome"] for x in self.rem.buscar("novalg")]
        self.assertEqual(nomes, ["Novalgina"])

    def test_principio_ativo_acha_as_marcas(self):
        nomes = [x["nome"] for x in self.rem.buscar("dipirona")]
        # nome que começa com "dipirona" primeiro, depois marcas com dipirona no princípio
        self.assertEqual(nomes[0], "Dipirona Monoidratada")
        self.assertIn("Novalgina", nomes)
        self.assertIn("Anador", nomes)
        self.assertIn("Dorflex", nomes)

    def test_texto_curto_nao_busca(self):
        self.assertEqual(self.rem.buscar("d"), [])

    def test_apresentacoes(self):
        self.assertEqual(len(self.rem.apresentacoes("novalgina")), 2)
        self.assertEqual(self.rem.apresentacoes("Cerveja"), [])

    def test_principio(self):
        self.assertEqual(self.rem.principio("Tylenol"), "Paracetamol")
        self.assertEqual(self.rem.principio("paracetamol"), "Paracetamol")
        self.assertIsNone(self.rem.principio("Cerveja"))

    def test_sem_arquivo_nao_quebra(self):
        vazio = Remedios(os.path.join(tempfile.mkdtemp(), "nao-existe.db"))
        self.assertFalse(vazio.disponivel)
        self.assertEqual(vazio.buscar("dipirona"), [])
        self.assertEqual(vazio.apresentacoes("Novalgina"), [])
        self.assertIsNone(vazio.principio("Novalgina"))

    def test_catalogo_real_do_projeto(self):
        if not os.path.exists(arquivo.CAMINHO_PADRAO):
            self.skipTest("catálogo ainda não gerado")
        real = Remedios()
        try:
            self.assertIn("Novalgina", [x["nome"] for x in real.buscar("novalg")])
            self.assertTrue(real.apresentacoes("Novalgina"))
        finally:
            real.fechar()


class TestSugestoes(unittest.TestCase):
    def test_suas_primeiro_sem_repetir(self):
        proprias = [{"id": 5, "nome": "Novalgina", "categoria": "Remédios", "local": "botica", "unidade": "caixa",
                     "principio": ""}]
        do_catalogo = [{"nome": "Novalgina", "chave": "novalgina", "principio": "Dipirona"},
                       {"nome": "Anador", "chave": "anador", "principio": "Dipirona"}]
        s = juntar_sugestoes(proprias, do_catalogo)
        self.assertEqual([x["nome"] for x in s], ["Novalgina", "Anador"])
        self.assertFalse(s[0]["doCatalogo"])
        self.assertTrue(s[1]["doCatalogo"])
        self.assertEqual(s[1]["categoria"], "Remédios")

    def test_limite(self):
        do_catalogo = [{"nome": f"R{i}", "chave": f"r{i}", "principio": ""} for i in range(20)]
        self.assertEqual(len(juntar_sugestoes([], do_catalogo, limite=8)), 8)


class TestEstoqueBotica(unittest.TestCase):
    def setUp(self):
        self.rem = remedios_de_teste()
        self.banco = Banco(":memory:")
        self.catalogo = Catalogo(self.banco)
        self.estoque = Estoque(self.banco, self.catalogo, self.rem)

    def tearDown(self):
        self.banco.fechar()
        self.rem.fechar()

    def test_guarda_principio_e_apresentacao(self):
        self.estoque.adicionar("Novalgina", "Remédios", 1, "caixa", "botica", None, "1 G COM CT X 10")
        item = self.estoque.itens("botica")[0]
        self.assertEqual(item["principio"], "Dipirona Monoidratada")
        self.assertEqual(item["apresentacao"], "1 G COM CT X 10")

    def test_busca_da_botica_pelo_principio(self):
        self.estoque.adicionar("Novalgina", "Remédios", 1, "caixa", "botica", None)
        self.estoque.adicionar("Tylenol", "Remédios", 1, "caixa", "botica", None)
        achados = self.estoque.listar("botica", busca="dipirona")["itens"]
        self.assertEqual([i["nome"] for i in achados], ["Novalgina"])

    def test_livro_e_autocompletar_pelo_principio(self):
        self.estoque.adicionar("Anador", "Remédios", 1, "caixa", "botica", None)
        # "Dipirona" já vem na lista inicial; o Anador aparece pelo princípio ativo
        self.assertIn("Anador", [i["nome"] for i in self.catalogo.listar(busca="dipirona")["itens"]])
        self.assertEqual([s["nome"] for s in self.catalogo.sugestoes("dipir")], ["Dipirona", "Anador"])
        self.assertEqual(self.catalogo.obter(self.catalogo.achar("Anador"))["principio"], "Dipirona Monoidratada")

    def test_fora_da_botica_nao_preenche(self):
        self.estoque.adicionar("Paracetamol", "Outros", 1, "un", "despensa", None)
        self.assertEqual(self.estoque.itens("despensa")[0]["principio"], "")

    def test_editar_troca_apresentacao(self):
        i = self.estoque.adicionar("Novalgina", "Remédios", 1, "caixa", "botica", None, "1 G COM CT X 10")
        self.estoque.editar(i, "Novalgina", "Remédios", 1, "caixa", "botica", None, "")
        self.assertEqual(self.estoque.itens("botica")[0]["apresentacao"], "")

    def test_preenche_itens_antigos_da_botica(self):
        sem = Estoque(self.banco, self.catalogo)  # como era antes: sem catálogo de remédios
        sem.adicionar("Tylenol", "Remédios", 1, "caixa", "botica", None)
        sem.adicionar("Leite", "Laticínios", 1, "L", "geladeira", None)
        # Tylenol e o "Paracetamol" da lista inicial (que é o próprio princípio ativo); o Leite não
        self.assertEqual(preencher_principios(self.banco.con, self.rem), 2)
        self.assertEqual(self.estoque.itens("botica")[0]["principio"], "Paracetamol")
        self.assertEqual(self.estoque.itens("geladeira")[0]["principio"], "")


class TestMigracao(unittest.TestCase):
    def test_banco_novo_tem_as_colunas(self):
        banco = Banco(":memory:")
        try:
            colunas = {r[1] for r in banco.con.execute("PRAGMA table_info(itens)")}
            self.assertIn("apresentacao", colunas)
            colunas = {r[1] for r in banco.con.execute("PRAGMA table_info(catalogo)")}
            self.assertIn("principio_ativo", colunas)
        finally:
            banco.fechar()


if __name__ == "__main__":
    unittest.main()
