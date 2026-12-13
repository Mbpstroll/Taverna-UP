import os
import sqlite3
import tempfile
import unittest

from tests.base import DADOS, RAIZ  # noqa: F401  (ajusta o caminho e a pasta de dados de teste)
from taverna import fotos
from taverna.banco import Banco
from taverna.estoque import Estoque
from taverna.itens import Catalogo
from taverna.itens.nomes import variacoes
from taverna.receitas import Receitas
from taverna.receitas.importar import Importador
from tests import rede_falsa


class Base(unittest.TestCase):
    def setUp(self):
        self.banco = Banco(":memory:")
        self.c = Catalogo(self.banco)
        self.e = Estoque(self.banco, self.c)
        self.r = Receitas(self.banco, self.c)

    def tearDown(self):
        self.banco.fechar()

    def receita(self, *ingredientes, nome="R"):
        return self.r.salvar({"id": 0, "tipo": "drink", "nome": nome, "categoria": "Com álcool",
                              "ingredientes": [{"nome": n, "quantidade": "1", "unidade": "un"} for n in ingredientes]})


class TestSemDuplicar(Base):
    def test_variacoes(self):
        self.assertIn("limao", variacoes("Limões"))
        self.assertIn("acucar", variacoes("Açúcares"))
        self.assertIn("paes", variacoes("Pão"))

    def test_mesmo_item_em_todo_lugar(self):
        self.e.adicionar("limao", "Outros", 2, "un", "geladeira", None)
        self.receita("Limões")
        total = self.c.listar(busca="lim")["itens"]
        self.assertEqual(len(total), 1)
        self.assertEqual(total[0]["nome"], "Limão")  # já existia nas sugestões iniciais
        self.assertEqual(total[0]["receitas"], 1)
        self.assertEqual(total[0]["emCasa"], "2 un")

    def test_nomes_diferentes_nao_juntam(self):
        self.receita("Limão", "Limão-siciliano")
        self.assertNotEqual(self.c.achar("Limão"), self.c.achar("Limão-siciliano"))


class TestRenomear(Base):
    def test_renomear_muda_em_todo_lugar(self):
        self.e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", None)
        rid = self.receita("Leite")
        item = self.c.achar("Leite")
        self.assertTrue(self.c.renomear(item, "Leite integral")["ok"])
        self.assertEqual(self.e.itens("geladeira")[0]["nome"], "Leite integral")
        self.assertEqual(self.r.obter(rid)["ingredientes"][0]["nome"], "Leite integral")

    def test_nome_antigo_continua_achando(self):
        item = self.c.achar("Leite")
        self.c.renomear(item, "Leite integral")
        self.assertEqual(self.c.achar("leite"), item)
        self.assertEqual(self.c.sugestoes("leite")[0]["nome"], "Leite integral")

    def test_renomear_pra_nome_existente_pede_juntar(self):
        r = self.c.renomear(self.c.achar("Queijo"), "Leite")
        self.assertFalse(r["ok"])
        self.assertEqual(r["conflitoNome"], "Leite")

    def test_renomear_e_importar_nao_duplica(self):
        rede_falsa.instalar()
        imp = Importador(self.r)
        try:
            res = imp.marcar_importadas(imp.buscar_rede("drink", "mojito"))
            imp.salvar_importada("drink", res[0], None)
            limao = self.c.achar("Lime")
            self.c.renomear(limao, "Limão taiti")
            antes = self.c.listar()["contagem"]["total"]
            imp.salvar_importada("drink", res[1], None)  # Virgin Mojito também usa "Lime"
            self.assertEqual(self.c.listar()["contagem"]["total"], antes + 1)  # só "Xarope de açúcar" é novo
            nomes = [i["nome"] for i in self.r.obter(self.r.ja_importada("thecocktaildb", "12528"))["ingredientes"]]
            self.assertIn("Limão taiti", nomes)
        finally:
            imp.fechar()


class TestJuntarApagar(Base):
    def test_juntar(self):
        self.e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", None)
        self.e.adicionar("Leite de caixinha", "Laticínios", 2, "L", "geladeira", None)
        rid = self.receita("Leite de caixinha")
        fica, sai = self.c.achar("Leite"), self.c.achar("Leite de caixinha")
        self.c.juntar(fica, sai, fica, fica)
        self.assertEqual(self.c.achar("Leite de caixinha"), fica)  # virou outro nome
        self.assertEqual(self.r.obter(rid)["ingredientes"][0]["nome"], "Leite")
        self.assertEqual(self.c.obter(fica)["estoque"][0]["quantidade"], "1 L")
        self.assertEqual(len(self.c.obter(fica)["estoque"]), 2)

    def test_juntar_ficando_com_o_outro_nome_e_foto(self):
        fica, sai = self.c.achar("Leite"), self.c.resolver("Leite fresco")
        with open(os.path.join(DADOS, "ingrediente.png"), "rb") as f:
            self.c.foto_da_api(sai, f.read())
        self.c.juntar(fica, sai, sai, sai)
        item = self.c.obter(fica)
        self.assertEqual(item["nome"], "Leite fresco")
        self.assertTrue(item["foto"])
        self.assertEqual(self.c.achar("Leite"), fica)

    def test_apagar_so_sem_uso(self):
        self.e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", None)
        with self.assertRaises(ValueError):
            self.c.apagar(self.c.achar("Leite"))
        sem_uso = self.c.achar("Atum")
        self.c.apagar(sem_uso)
        self.assertEqual(self.c.achar("Atum"), 0)


class TestFotos(Base):
    def test_foto_sua_nao_e_trocada_pela_api(self):
        item = self.c.achar("Leite")
        self.c.guardar_foto_arquivo(item, os.path.join(DADOS, "foto.jpg"))
        with open(os.path.join(DADOS, "ingrediente.png"), "rb") as f:
            self.assertFalse(self.c.foto_da_api(item, f.read()))
        dados = self.c.obter(item)
        self.assertTrue(dados["fotoMinha"])
        self.assertTrue(dados["foto"].endswith(".jpg"))

    def test_trocar_foto_apaga_a_antiga(self):
        item = self.c.achar("Leite")
        self.c.guardar_foto_arquivo(item, os.path.join(DADOS, "foto.jpg"))
        antiga = self.c.obter(item)["foto"]
        self.c.guardar_foto_arquivo(item, os.path.join(DADOS, "foto2.png"))
        self.assertFalse(os.path.exists(antiga))


class TestFiltrosPadroes(Base):
    def test_filtros(self):
        self.e.adicionar("Leite", "Laticínios", 1, "L", "geladeira", None)
        c = self.c.listar()["contagem"]
        self.assertEqual(c["sem_uso"], c["total"] - 1)
        self.assertEqual([i["nome"] for i in self.c.listar("todos", "", "geladeira")["itens"] if i["nome"] == "Leite"], ["Leite"])
        self.assertTrue(all(i["semUso"] for i in self.c.listar("sem_uso")["itens"]))

    def test_padroes_e_tipo_de_medida(self):
        item = self.c.resolver("Farinha de mandioca", unidade="kg")
        self.assertEqual(self.c.obter(item)["tipoMedida"], "peso")
        self.c.salvar_padroes(item, "Farinhas", "despensa", "kg", "peso")
        self.assertEqual(self.c.sugestoes("farinha de man")[0]["local"], "despensa")
        with self.assertRaises(ValueError):
            self.c.salvar_padroes(item, "", "", "", "tamanho")


class TestAtualizacaoDoBanco(unittest.TestCase):
    """Banco da v0.2.3 (esquema 3) atualizado pra lista central, com cópia de segurança."""

    def criar_banco_v3(self, caminho):
        from taverna.banco import esquema
        con = sqlite3.connect(caminho)
        con.row_factory = sqlite3.Row
        con.executescript(esquema.TABELAS)
        for versao, migrar in esquema.MIGRACOES[:3]:
            migrar(con)
        con.execute("INSERT OR REPLACE INTO meta VALUES ('schema','3')")
        agora = "2026-12-12T10:00:00"
        con.execute("INSERT INTO itens(nome,categoria,quantidade,unidade,local,validade,criado_em,atualizado_em) "
                    "VALUES ('leite','Laticínios',2,'L','geladeira','2026-12-20',?,?)", (agora, agora))
        con.execute("INSERT INTO receitas(tipo,nome,categoria,criado_em,atualizado_em) VALUES ('drink','Mojito','Com álcool',?,?)",
                    (agora, agora))
        con.execute("INSERT INTO receita_ingredientes(receita_id,ordem,nome,quantidade,unidade,nome_original) "
                    "VALUES (1,0,'Limão',1,'un','Lime')")
        con.execute("INSERT INTO receita_ingredientes(receita_id,ordem,nome,quantidade,unidade,nome_original) "
                    "VALUES (1,1,'Rum branco',50,'ml','Light rum')")
        arquivo = fotos.guardar_arquivo(os.path.join(DADOS, "ingrediente.png"), "ingredientes")
        con.execute("INSERT INTO ingrediente_fotos VALUES ('limao','Lime',?)", (arquivo,))
        con.commit()
        con.close()

    def test_migracao(self):
        pasta = tempfile.mkdtemp()
        caminho = os.path.join(pasta, "taverna.db")
        self.criar_banco_v3(caminho)
        banco = Banco(caminho)
        try:
            c = Catalogo(banco)
            e, r = Estoque(banco, c), Receitas(banco, c)
            self.assertEqual(e.itens("geladeira")[0]["nome"], "Leite")  # juntou com a sugestão "Leite"
            ings = r.obter(1)["ingredientes"]
            self.assertEqual([i["nome"] for i in ings], ["Limão", "Rum branco"])
            self.assertTrue(ings[0]["foto"])
            self.assertEqual(c.achar("Light rum"), ings[1]["itemId"])
            self.assertEqual(r.obter(1)["categorias"], ["Com álcool"])  # migração 7 (B-27)
            tabelas = {t[0] for t in banco.con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertNotIn("nomes_conhecidos", tabelas)
            self.assertNotIn("ingrediente_fotos", tabelas)
        finally:
            banco.fechar()
        copias = [f for f in os.listdir(pasta) if f.startswith("taverna-backup-v3")]
        self.assertEqual(len(copias), 1)
        velho = sqlite3.connect(os.path.join(pasta, copias[0]))
        self.assertEqual(velho.execute("SELECT valor FROM meta").fetchone()[0], "3")
        velho.close()

    def test_banco_novo_sem_copia(self):
        pasta = tempfile.mkdtemp()
        Banco(os.path.join(pasta, "taverna.db")).fechar()
        self.assertEqual([f for f in os.listdir(pasta) if "backup" in f], [])


if __name__ == "__main__":
    unittest.main()
