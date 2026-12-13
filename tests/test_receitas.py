import json
import os
import unittest

from tests import rede_falsa
from tests.base import DADOS, fechar_tudo, receitas_vazias
from taverna import fotos
from taverna.receitas.importadores import cocktaildb, mealdb, rede
from taverna.receitas.importar import Importador


def _json(nome):
    with open(os.path.join(DADOS, nome), encoding="utf-8") as f:
        return json.load(f)


class TestRepositorio(unittest.TestCase):
    def setUp(self):
        self.r = receitas_vazias()
        self.id = self.r.salvar({"id": 0, "tipo": "drink", "nome": "Caipirinha", "categoria": "Com álcool",
                                 "preparo": "Macere.", "ingredientes": [
                                     {"quantidade": "1", "unidade": "un", "nome": "Limão"},
                                     {"quantidade": "", "unidade": "a gosto", "nome": "Gelo"},
                                     {"quantidade": "5", "unidade": "ml", "nome": "  "}]})  # sem nome: ignorado

    def test_obter(self):
        rec = self.r.obter(self.id)
        self.assertEqual([i["nome"] for i in rec["ingredientes"]], ["Limão", "Gelo"])
        self.assertEqual(rec["ingredientes"][1]["texto"], "a gosto")
        self.assertTrue(rec["temPreparo"])

    def test_filtros(self):
        self.r.salvar({"id": 0, "tipo": "drink", "nome": "Limonada", "categoria": "Sem álcool"})
        self.r.salvar({"id": 0, "tipo": "comida", "nome": "Bolo", "categoria": "Sobremesa"})
        lista = self.r.listar("drink")
        self.assertEqual(lista["contagem"]["total"], 2)
        sem_alcool = str(self.r.categorias.por_nome("drink", "Sem álcool"))
        self.assertEqual(lista["contagem"][sem_alcool], 1)
        self.assertEqual([i["nome"] for i in self.r.listar("drink", "Sem álcool")["itens"]], ["Limonada"])
        self.assertEqual([i["nome"] for i in self.r.listar("drink", busca="limao")["itens"]], ["Caipirinha"])  # pelo ingrediente
        self.assertEqual([i["nome"] for i in self.r.listar("drink", busca="lim")["itens"]], ["Caipirinha", "Limonada"])

    def test_favorita(self):
        self.r.alternar_favorita(self.id)
        self.assertEqual(self.r.listar("drink", so_favoritas=True)["contagem"]["favoritas"], 1)
        self.r.alternar_favorita(self.id)
        self.assertEqual(self.r.listar("drink", so_favoritas=True)["itens"], [])

    def test_editar_troca_ingredientes(self):
        self.r.salvar({"id": self.id, "tipo": "drink", "nome": "Caipirinha", "categoria": "Com álcool",
                       "ingredientes": [{"quantidade": "60", "unidade": "ml", "nome": "Cachaça"}]})
        self.assertEqual([i["nome"] for i in self.r.obter(self.id)["ingredientes"]], ["Cachaça"])

    def test_validacao(self):
        with self.assertRaises(ValueError):
            self.r.salvar({"id": 0, "tipo": "drink", "nome": " ", "categoria": "Com álcool"})
        with self.assertRaises(ValueError):
            self.r.salvar({"id": 0, "tipo": "drink", "nome": "X", "categoria": "Sobremesa"})
        with self.assertRaises(ValueError):
            self.r.salvar({"id": 0, "tipo": "drink", "nome": "X", "categoria": "Com álcool",
                           "ingredientes": [{"quantidade": "muito", "nome": "Gelo"}]})
        self.assertEqual(self.r.listar("drink")["contagem"]["total"], 1)  # nada pela metade

    def test_apagar_leva_a_foto(self):
        nome = fotos.guardar_arquivo(os.path.join(DADOS, "foto.jpg"))
        rid = self.r.salvar({"id": 0, "tipo": "drink", "nome": "Com foto", "categoria": "Com álcool", "foto": nome})
        self.assertTrue(fotos.caminho(nome))
        self.r.remover(rid)
        self.assertEqual(fotos.caminho(nome), "")


class TestFotos(unittest.TestCase):
    def test_aceita_jpg_e_png(self):
        self.assertTrue(fotos.guardar_arquivo(os.path.join(DADOS, "foto.jpg")).endswith(".jpg"))
        self.assertTrue(fotos.guardar_arquivo(os.path.join(DADOS, "foto2.png")).endswith(".png"))

    def test_recusa_outros(self):
        with self.assertRaises(ValueError):
            fotos.guardar_bytes(b"<html>nao sou imagem</html>")
        with self.assertRaises(ValueError):
            fotos.guardar_bytes(b"\xff\xd8\xff" + b"0" * (4 * 1024 * 1024))

    def test_caminho_nao_sai_da_pasta(self):
        self.assertEqual(fotos.caminho("../taverna.db"), "")


class TestImportadores(unittest.TestCase):
    def test_cocktaildb(self):
        p = cocktaildb.converter(_json("cocktaildb_mojito.json")["drinks"][0])
        self.assertEqual((p["nome"], p["categoria"]), ("Mojito", "Com álcool"))
        self.assertEqual(p["ingredientes"][0]["nome"], "Rum branco")
        self.assertEqual(p["ingredientes"][0]["texto"], "75 ml")
        self.assertNotIn("preparo", p)
        self.assertNotIn("Muddle", json.dumps(p))  # modo de preparo nunca entra

    def test_sem_alcool(self):
        p = cocktaildb.converter(_json("cocktaildb_mojito.json")["drinks"][1])
        self.assertEqual(p["categoria"], "Sem álcool")

    def test_mealdb(self):
        p = mealdb.converter(_json("mealdb_arrabiata.json")["meals"][0])
        self.assertEqual(p["categoria"], "Prato principal")
        self.assertEqual(len(p["ingredientes"]), 8)
        self.assertEqual(p["ingredientes"][1]["nome"], "Azeite")
        self.assertEqual(p["ingredientes"][1]["texto"], "1/4 xícara")

    def test_so_sites_permitidos(self):
        for url in ("http://www.thecocktaildb.com/x", "https://exemplo.com/x.jpg", "file:///etc/passwd"):
            with self.subTest(url=url), self.assertRaises(rede.ErroRede):
                rede.baixar(url, 100)


class TestImportacao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rede_falsa.instalar()

    def setUp(self):
        self.r = receitas_vazias()
        self.imp = Importador(self.r)

    def tearDown(self):
        self.imp.fechar()

    def test_buscar_e_importar(self):
        resultados = self.imp.marcar_importadas(self.imp.buscar_rede("drink", "mojito"))
        self.assertEqual(len(resultados), 2)
        self.assertTrue(os.path.exists(resultados[0]["previa"]))
        self.assertEqual(resultados[0]["jaImportada"], 0)
        rid = self.imp.salvar_importada("drink", resultados[0], self.imp.baixar_foto(resultados[0]))
        rec = self.r.obter(rid)
        self.assertEqual((rec["fonteNome"], rec["preparo"]), ("TheCocktailDB", ""))
        self.assertTrue(rec["foto"])
        # importar de novo não duplica
        self.assertEqual(self.imp.salvar_importada("drink", resultados[0], None), rid)
        self.assertEqual(self.imp.marcar_importadas(resultados)[0]["jaImportada"], rid)

    def test_fotos_dos_ingredientes(self):
        resultados = self.imp.marcar_importadas(self.imp.buscar_rede("drink", "mojito"))
        faltando = self.imp.ingredientes_sem_foto(resultados[0])
        self.assertEqual(len(faltando), 5)
        baixadas = self.imp.baixar_fotos_ingredientes(faltando)
        self.assertNotIn("Água com gás", baixadas)  # site sem foto: fica a inicial
        rid = self.imp.salvar_importada("drink", resultados[0], None, baixadas)
        ings = {i["nome"]: i for i in self.r.obter(rid)["ingredientes"]}
        self.assertTrue(ings["Limão"]["foto"])
        self.assertEqual(self.r.catalogo.achar("Lime"), ings["Limão"]["itemId"])  # nome em inglês guardado
        self.assertEqual(ings["Água com gás"]["foto"], "")
        # receita feita à mão reaproveita a foto já baixada (sem acento e no plural também)
        manual = self.r.salvar({"id": 0, "tipo": "drink", "nome": "Caipirinha", "categoria": "Com álcool",
                                "ingredientes": [{"nome": "Limões"}, {"nome": "Açúcares"}, {"nome": "Cachaça"}]})
        fotos_manual = {i["nome"]: bool(i["foto"]) for i in self.r.obter(manual)["ingredientes"]}
        self.assertEqual(fotos_manual, {"Limão": True, "Açúcar": True, "Cachaça": False})  # o nome vem da lista central
        # a próxima importação não baixa de novo o que já tem
        self.assertEqual([i["nome"] for i in self.imp.ingredientes_sem_foto(resultados[1])], ["Xarope de açúcar", "Água com gás"])

    def test_nada_encontrado(self):
        self.assertEqual(self.imp.buscar_rede("drink", "zzz"), [])

    def test_sem_internet(self):
        with self.assertRaises(rede.ErroRede):
            self.imp.buscar_rede("comida", "erro")


def tearDownModule():
    fechar_tudo()


if __name__ == "__main__":
    unittest.main()
