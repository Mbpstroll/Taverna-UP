"""Listas de compras salvas (plano em claude/plano-listas-de-compras.md), incluindo os cuidados da checagem de bugs."""
import os
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from taverna.compras.listas import Listas
from tests import base


class Base(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()
        self.c = base.compras_de(self.e)
        self.l = Listas(SimpleNamespace(con=self.e.con), self.e.catalogo, self.c)
        self.fixa = self.l.fixa_id()

    def tearDown(self):
        base.fechar_tudo()

    def nomes(self, lista_id, parte="pendentes"):
        return [i["nome"] for i in self.l.itens(lista_id)[parte]]

    def linha(self, lista_id, nome):
        dados = self.l.itens(lista_id)
        return [i for i in dados["pendentes"] + dados["comprados"] if i["nome"] == nome][0]["linhaId"]

    def entradas(self, nome):
        return [i for i in self.e.itens() if i["nome"] == nome]


class TestListas(Base):
    def test_faltando_em_casa_existe_e_e_fixa(self):
        abertas = self.l.abertas()
        self.assertEqual(abertas[0]["nome"], "Faltando em casa")
        self.assertTrue(abertas[0]["fixa"])
        with self.assertRaises(ValueError):
            self.l.apagar(self.fixa)
        with self.assertRaises(ValueError):
            self.l.renomear(self.fixa, "Outra")

    def test_criar_nome_repetido(self):
        self.l.criar("Churrasco")
        with self.assertRaises(ValueError):
            self.l.criar("churrasco")
        self.assertEqual(self.l.nome_livre("Churrasco"), "Churrasco 2")
        with self.assertRaises(ValueError):
            self.l.criar("   ")

    def test_comprei_risca_e_guarda_no_estoque(self):
        lista = self.l.criar("Churrasco")
        self.l.adicionar(lista, "Carvão", "2", "pacote")
        self.l.adicionar(lista, "Linguiça", "1", "kg")
        resultado = self.l.comprei(self.linha(lista, "Carvão"), self.e)
        self.assertEqual(resultado, "")
        self.assertEqual(self.nomes(lista), ["Linguiça"])
        riscado = self.l.itens(lista)["comprados"][0]
        self.assertEqual(riscado["textoComprado"], "guardou 2 pacotes em Despensa")  # item novo cai na despensa
        carvao = self.entradas("Carvão")[0]
        self.assertEqual((carvao["quantidade"], carvao["status"]), (2, "conferir"))
        self.assertEqual(self.l.abertas()[1]["resumo"], "1 de 2 comprados")

    def test_toque_duplo_nao_guarda_duas_vezes(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Banana")
        self.l.adicionar(lista, "Maçã")
        linha = self.linha(lista, "Banana")
        self.l.comprei(linha, self.e)
        self.l.comprei(linha, self.e)
        self.assertEqual(len(self.entradas("Banana")), 1)

    def test_ultimo_comprado_vai_pro_historico_e_desfazer_reabre(self):
        lista = self.l.criar("Churrasco")
        self.l.adicionar(lista, "Carvão")
        self.assertEqual(self.l.comprei(self.linha(lista, "Carvão"), self.e), "concluida")
        self.assertNotIn("Churrasco", [x["nome"] for x in self.l.abertas()])
        self.assertEqual(self.l.historico()[0]["nome"], "Churrasco")
        # "Lista concluída · Desfazer": volta a lista e tira do estoque (a entrada está igual)
        self.assertEqual(self.l.desfazer(self.linha(lista, "Carvão")), {"estoque": True})
        self.assertIn("Churrasco", [x["nome"] for x in self.l.abertas()])
        self.assertEqual(self.nomes(lista), ["Carvão"])
        self.assertEqual(self.entradas("Carvão"), [])

    def test_desfazer_nao_mexe_no_estoque_se_a_entrada_mudou(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Leite", "2", "L")
        self.l.adicionar(lista, "Pão")
        linha = self.linha(lista, "Leite")
        self.l.comprei(linha, self.e)
        entrada = self.entradas("Leite")[0]["id"]
        self.e.mudar_quantidade(entrada, -1)  # usou um
        self.assertEqual(self.l.desfazer(linha), {"estoque": False})
        self.assertEqual(len(self.entradas("Leite")), 1)
        self.assertIn("Leite", self.nomes(lista))

    def test_desfazer_com_entrada_apagada(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Leite")
        self.l.adicionar(lista, "Pão")
        linha = self.linha(lista, "Leite")
        self.l.comprei(linha, self.e)
        self.e.remover(self.entradas("Leite")[0]["id"])
        self.assertEqual(self.l.desfazer(linha), {"estoque": False})

    def test_tudo_retirado_apaga_a_lista(self):
        lista = self.l.criar("Talvez")
        self.l.adicionar(lista, "Vinho")
        self.assertEqual(self.l.retirar(self.linha(lista, "Vinho")), "apagada")
        self.assertEqual([x["nome"] for x in self.l.abertas()], ["Faltando em casa"])
        self.assertEqual(self.l.historico(), [])

    def test_lista_nova_vazia_nao_conclui(self):
        lista = self.l.criar("Vazia")
        self.assertIn("Vazia", [x["nome"] for x in self.l.abertas()])
        self.assertEqual(self.l.abertas()[1]["resumo"], "vazia")
        self.assertEqual(self.l.itens(lista)["lista"]["concluida"], False)

    def test_retirar_o_ultimo_com_algo_comprado_conclui(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Banana")
        self.l.adicionar(lista, "Maçã")
        self.l.comprei(self.linha(lista, "Banana"), self.e)
        self.assertEqual(self.l.retirar(self.linha(lista, "Maçã")), "concluida")
        self.assertEqual(self.l.historico()[0]["comprados"], 1)

    def test_mesmo_item_em_duas_listas_anda_sozinho(self):
        a = self.l.criar("Churrasco")
        b = self.l.criar("Mês")
        self.l.adicionar(a, "Carvão")
        self.l.adicionar(a, "Sal grosso")
        self.l.adicionar(b, "Carvão")
        self.l.comprei(self.linha(a, "Carvão"), self.e)
        self.assertEqual(self.nomes(b), ["Carvão"])  # comprar numa não mexe na outra

    def test_guardar_pela_geladeira_nao_tira_das_listas_com_nome(self):
        lista = self.l.criar("Churrasco")
        self.l.adicionar(lista, "Cerveja")
        self.l.adicionar(self.fixa, "Cerveja")
        self.e.adicionar("Cerveja", "Bebidas", 6, "lata", "geladeira", None)
        self.assertEqual(self.nomes(lista), ["Cerveja"])
        self.assertNotIn("Cerveja", self.nomes(self.fixa))  # na fixa, guardar tira (como antes)

    def test_comprei_na_faltando_em_casa_tira_da_lista(self):
        self.l.adicionar(self.fixa, "Fermento", "2", "pacote")
        self.l.comprei(self.linha(self.fixa, "Fermento"), self.e)
        self.assertEqual(self.nomes(self.fixa), [])
        self.assertEqual(self.l.itens(self.fixa)["comprados"], [])
        self.assertEqual(self.entradas("Fermento")[0]["quantidade"], 2)

    def test_automatico_na_faltando_em_casa(self):
        leite = self.e.catalogo.resolver("Leite", local="geladeira", unidade="L")
        self.c.definir_minimo(leite, 2, "L")
        itens = self.l.itens(self.fixa)["pendentes"]
        self.assertTrue(itens[0]["automatico"])
        self.assertEqual(self.l.abertas()[0]["resumo"], "1 item")
        self.l.comprei_automatico(leite, self.e)
        self.assertEqual(self.nomes(self.fixa), [])
        self.assertEqual(self.entradas("Leite")[0]["local"], "geladeira")

    def test_usar_de_novo(self):
        lista = self.l.criar("Churrasco")
        self.l.adicionar(lista, "Carvão", "2", "pacote")
        self.l.comprei(self.linha(lista, "Carvão"), self.e)
        nova = self.l.usar_de_novo(lista)
        dados = self.l.itens(nova)
        self.assertTrue(dados["lista"]["nome"].startswith("Churrasco "))
        self.assertEqual([(i["nome"], i["texto"]) for i in dados["pendentes"]], [("Carvão", "2 pacotes")])

    def test_historico_guarda_o_nome_e_item_pode_ser_apagado(self):
        lista = self.l.criar("Festa")
        self.l.adicionar(lista, "Guardanapo")
        self.l.comprei(self.linha(lista, "Guardanapo"), self.e)
        guardanapo = self.e.catalogo.achar("Guardanapo")
        self.e.remover(self.entradas("Guardanapo")[0]["id"])
        self.e.catalogo.apagar(guardanapo)  # histórico não conta como uso
        self.assertEqual(self.l.itens(lista)["comprados"][0]["nome"], "Guardanapo")
        nova = self.l.usar_de_novo(lista)  # volta pelo nome salvo
        self.assertEqual(self.nomes(nova), ["Guardanapo"])

    def test_item_em_lista_aberta_conta_como_uso(self):
        lista = self.l.criar("Festa")
        self.l.adicionar(lista, "Copo descartável")
        with self.assertRaises(ValueError):
            self.e.catalogo.apagar(self.e.catalogo.achar("Copo descartável"))

    def test_nao_repete_na_mesma_lista(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Banana")
        self.l.adicionar(lista, "Uva")
        with self.assertRaises(ValueError):
            self.l.adicionar(lista, "bananas")
        self.l.comprei(self.linha(lista, "Banana"), self.e)
        with self.assertRaises(ValueError):
            self.l.adicionar(lista, "Banana")  # já foi comprado nesta lista

    def test_adicionar_itens_pula_repetidos(self):
        lista = self.l.criar("Bolo")
        farinha = self.e.catalogo.resolver("Farinha")
        acucar = self.e.catalogo.resolver("Açúcar")
        self.l.adicionar(lista, "Farinha")
        self.assertEqual(self.l.adicionar_itens(lista, [(farinha, 500, "g"), (acucar, 2, "xícara")]), 1)
        acucar_linha = [i for i in self.l.itens(lista)["pendentes"] if i["nome"] == "Açúcar"][0]
        self.assertEqual(acucar_linha["texto"], "")  # xícara não é unidade do estoque

    def test_mandar_pra_lista(self):
        lista = self.l.criar("Mês")
        fermento = self.c.adicionar("Fermento", "1", "pacote")
        self.l.mandar_pra_lista(lista, fermento, 1, "pacote")
        self.assertEqual(self.nomes(lista), ["Fermento"])
        self.assertEqual(self.nomes(self.fixa), ["Fermento"])  # continua lá
        with self.assertRaises(ValueError):
            self.l.mandar_pra_lista(lista, fermento)

    def test_ultima_escolhida(self):
        self.assertEqual(self.l.ultima_escolhida(), self.fixa)
        lista = self.l.criar("Bolo")
        self.l.lembrar_escolhida(lista)
        self.assertEqual(self.l.ultima_escolhida(), lista)
        self.l.apagar(lista)
        self.assertEqual(self.l.ultima_escolhida(), self.fixa)  # não existe mais: volta pra fixa

    def test_juntar_itens_na_mesma_lista(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Café", "1", "pacote")
        self.l.adicionar(lista, "Café em pó", "2", "pacote")
        cafe, em_po = self.e.catalogo.achar("Café"), self.e.catalogo.achar("Café em pó")
        self.e.catalogo.juntar(cafe, em_po, cafe, cafe)
        itens = self.l.itens(lista)["pendentes"]
        self.assertEqual([(i["nome"], i["quantidade"]) for i in itens], [("Café", 3)])

    def test_juntar_fica_o_que_falta_comprar(self):
        lista = self.l.criar("Feira")
        self.l.adicionar(lista, "Café")
        self.l.adicionar(lista, "Café em pó")
        self.l.adicionar(lista, "Pão")
        self.l.comprei(self.linha(lista, "Café"), self.e)
        cafe, em_po = self.e.catalogo.achar("Café"), self.e.catalogo.achar("Café em pó")
        self.e.remover(self.entradas("Café")[0]["id"])
        self.e.catalogo.juntar(cafe, em_po, cafe, cafe)
        self.assertIn("Café", self.nomes(lista))
        self.assertEqual(self.l.itens(lista)["comprados"], [])


class TestMigracao(unittest.TestCase):
    def test_lista_antiga_vira_faltando_em_casa(self):
        from taverna.banco import Banco, esquema
        pasta = tempfile.mkdtemp()
        caminho = os.path.join(pasta, "t.db")
        originais = esquema.MIGRACOES[:]
        try:
            esquema.MIGRACOES[:] = originais[:10]
            b = Banco(caminho)
            cur = b.con.execute("INSERT INTO catalogo(nome, chave, usos, criado_em, atualizado_em) "
                                "VALUES ('Fermento','fermento-teste',0,'x','x')")
            b.con.execute("INSERT INTO compras(item_id, quantidade, unidade, criado_em) VALUES (?, 2, 'pacote', '2026-12-01')",
                          (cur.lastrowid,))
            b.con.commit()
            b.fechar()
        finally:
            esquema.MIGRACOES[:] = originais
        b = Banco(caminho)
        try:
            self.assertIsNone(b.con.execute("SELECT 1 FROM sqlite_master WHERE name='compras'").fetchone())
            r = b.con.execute("""SELECT l.nome, l.fixa, li.nome_salvo, li.quantidade FROM lista_itens li
                                 JOIN listas l ON l.id = li.lista_id""").fetchone()
            self.assertEqual(tuple(r), ("Faltando em casa", 1, "Fermento", 2))
            self.assertTrue(any(n.startswith("taverna-backup") for n in os.listdir(pasta)))
        finally:
            b.fechar()

    def test_banco_novo_tem_so_uma_fixa(self):
        e = base.estoque_vazio()
        try:
            self.assertEqual(e.con.execute("SELECT COUNT(*) FROM listas WHERE fixa=1").fetchone()[0], 1)
        finally:
            base.fechar_tudo()
