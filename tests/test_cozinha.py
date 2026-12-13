"""Etapa 3 (v0.3.0): "dá pra fazer", "falta X", itens ligados, "tenho sempre" e "Pôr o que falta na lista"."""
import unittest
from types import SimpleNamespace

from taverna.cozinha import Disponibilidade
from taverna.cozinha.unidades import normalizar
from taverna.receitas import Receitas
from tests import base


class TestUnidades(unittest.TestCase):
    def test_a_gosto(self):
        for qtd, un in ((None, "a gosto"), (1, "pitada"), (1, "pingo"), (None, "pra decorar"),
                        (None, "completar"), (0, "ml"), (None, "")):
            self.assertEqual(normalizar(qtd, un), (None, "a gosto"), (qtd, un))

    def test_un(self):
        self.assertEqual(normalizar(1, "un (só o suco)"), (1.0, "un"))
        self.assertEqual(normalizar(2, ""), (2.0, "un"))
        self.assertEqual(normalizar(1, "l"), (1.0, "L"))
        self.assertEqual(normalizar(2, "xícara"), (2.0, "xícara"))


class Base(unittest.TestCase):
    def setUp(self):
        self.e = base.estoque_vazio()
        banco = SimpleNamespace(con=self.e.con)
        self.r = Receitas(banco, self.e.catalogo)
        self.d = Disponibilidade(banco)
        self.c = base.compras_de(self.e)

    def tearDown(self):
        base.fechar_tudo()

    def receita(self, nome, *ingredientes, tipo="drink"):
        return self.r.salvar({"id": 0, "tipo": tipo, "nome": nome, "categoria": "Com álcool" if tipo == "drink" else "Lanche",
                              "ingredientes": [{"quantidade": q, "unidade": u, "nome": n} for q, u, n in ingredientes]})

    def guardar(self, nome, qtd, un, local="geladeira", validade=None):
        return self.e.adicionar(nome, "Outros", qtd, un, local, validade)

    def estados(self, rid):
        return [(i["nome"], i["estado"]) for i in self.d.detalhe(rid)["ingredientes"]]


class TestDaPraFazer(Base):
    def test_tem_tudo(self):
        rid = self.receita("Caipirinha", ("1", "un", "Limão"), ("60", "ml", "Cachaça"), ("", "a gosto", "Açúcar"))
        self.guardar("Limão", 3, "un")
        self.guardar("Cachaça", 1, "L", "despensa")
        self.guardar("Açúcar", 1, "kg", "despensa")
        d = self.d.detalhe(rid)
        self.assertEqual(d["estado"], "da")
        self.assertEqual(d["faltam"], 0)

    def test_falta_e_pouco(self):
        rid = self.receita("Limonada", ("2", "un", "Limão"), ("500", "ml", "Água"), ("", "a gosto", "Gelo"))
        self.guardar("Água", 200, "ml")
        d = self.d.detalhe(rid)
        self.assertEqual(d["estado"], "falta")
        self.assertEqual(d["faltam"], 3)
        self.assertEqual(self.estados(rid), [("Limão", "falta"), ("Água", "pouco"), ("Gelo", "falta")])
        self.assertEqual(d["ingredientes"][1]["texto"], "tem 200 de 500 ml")

    def test_entrada_zerada_nao_conta(self):
        rid = self.receita("Salgado", ("", "a gosto", "Sal"))
        sal = self.guardar("Sal", 1, "kg", "despensa")
        self.e.mudar_quantidade(sal, -1)
        self.assertEqual(self.estados(rid), [("Sal", "falta")])

    def test_vencido_botica_e_alforje_nao_contam(self):
        rid = self.receita("Chá", ("", "a gosto", "Mel"), ("", "a gosto", "Gengibre"))
        self.guardar("Mel", 1, "un", "geladeira", "2020-01-01")   # vencido
        self.guardar("Gengibre", 1, "un", "botica")                # botica não conta
        self.assertEqual(self.estados(rid), [("Mel", "falta"), ("Gengibre", "falta")])

    def test_converte_g_kg_e_ml_l(self):
        rid = self.receita("Bolo", ("500", "g", "Farinha"), ("1", "L", "Leite"), tipo="comida")
        self.guardar("Farinha", 1, "kg", "despensa")
        self.guardar("Leite", 600, "ml")
        self.guardar("Leite", 500, "ml")
        self.assertEqual(self.d.detalhe(rid)["estado"], "da")

    def test_unidade_que_nao_converte_e_confira(self):
        rid = self.receita("Doce", ("2", "colher (sopa)", "Açúcar"), ("1", "un", "Pão"), tipo="comida")
        self.guardar("Açúcar", 1, "kg", "despensa")
        self.guardar("Pão", 1, "pacote", "despensa")
        d = self.d.detalhe(rid)
        self.assertEqual(self.estados(rid), [("Açúcar", "confira"), ("Pão", "confira")])
        self.assertEqual(d["estado"], "da")  # confira não bloqueia

    def test_unidades_misturadas_vira_confira(self):
        rid = self.receita("Vitamina", ("500", "ml", "Leite"), tipo="comida")
        self.guardar("Leite", 200, "ml")
        self.guardar("Leite", 1, "caixa")
        self.assertEqual(self.estados(rid), [("Leite", "confira")])

    def test_suco_de_um_limao(self):
        rid = self.receita("Sour", ("1", "un (só o suco)", "Limão"))
        self.guardar("Limão", 2, "un")
        self.assertEqual(self.estados(rid), [("Limão", "tem")])

    def test_mesmo_item_duas_vezes_soma(self):
        rid = self.receita("Dupla", ("2", "un", "Limão"), ("2", "un", "Limão"))
        self.guardar("Limão", 3, "un")
        self.assertEqual([e for _, e in self.estados(rid)], ["tem", "pouco"])


class TestLivro(Base):
    def test_item_ligado(self):
        rid = self.receita("Sour", ("30", "ml", "Suco de limão"))
        self.guardar("Limão", 2, "un")
        self.assertEqual(self.estados(rid), [("Suco de limão", "falta")])  # sem ligar, não vale
        suco = self.e.catalogo.achar("Suco de limão")
        self.e.catalogo.ligar(suco, "limão")
        d = self.d.detalhe(rid)
        self.assertEqual(d["ingredientes"][0]["estado"], "confira")
        self.assertEqual(d["ingredientes"][0]["texto"], "usa Limão")
        self.assertEqual(d["estado"], "da")

    def test_ligacao_num_sentido_so(self):
        rid = self.receita("Só limão", ("1", "un", "Limão"))
        self.guardar("Suco de limão", 1, "L")
        self.e.catalogo.ligar(self.e.catalogo.resolver("Suco de limão"), "Limão")
        self.assertEqual(self.estados(rid), [("Limão", "falta")])

    def test_ligado_nao_usa_o_que_o_outro_ja_pegou(self):
        # Limão (1 un) e Suco de limão (ligado a Limão): com 1 limão só, um dos dois fica sem
        rid = self.receita("Duplo", ("30", "ml", "Suco de limão"), ("1", "un", "Limão"))
        self.guardar("Limão", 1, "un")
        self.e.catalogo.ligar(self.e.catalogo.achar("Suco de limão"), "Limão")
        self.assertEqual(self.estados(rid), [("Suco de limão", "falta"), ("Limão", "tem")])

    def test_ligar_erros(self):
        limao = self.e.catalogo.resolver("Limão")
        with self.assertRaises(ValueError):
            self.e.catalogo.ligar(limao, "limões")  # ele mesmo (plural)
        with self.assertRaises(ValueError):
            self.e.catalogo.ligar(limao, "Coisa que não existe")

    def test_juntar_nao_deixa_item_ligado_a_si_mesmo(self):
        suco = self.e.catalogo.resolver("Suco de limão")
        limao = self.e.catalogo.resolver("Limão")
        tangerina = self.e.catalogo.resolver("Tangerina")
        self.e.catalogo.ligar(suco, "Limão")
        self.e.catalogo.ligar(tangerina, "Suco de limão")
        self.e.catalogo.juntar(limao, suco, limao, limao)
        self.assertEqual(self.e.catalogo.pode_usar(limao), [])
        self.assertEqual(self.e.catalogo.pode_usar(tangerina), [{"id": limao, "nome": "Limão"}])

    def test_tenho_sempre(self):
        rid = self.receita("Água gelada", ("500", "ml", "Água"), ("", "a gosto", "Gelo"))
        for nome in ("Água", "Gelo"):
            self.e.catalogo.definir_sempre_tem(self.e.catalogo.achar(nome), True)
        d = self.d.detalhe(rid)
        self.assertEqual(d["estado"], "da")
        self.assertEqual(d["ingredientes"][1]["texto"], "tenho sempre")
        self.assertTrue(self.e.catalogo.obter(self.e.catalogo.achar("Gelo"))["sempreTem"])

    def test_apagar_item_apaga_ligacao(self):
        suco = self.e.catalogo.resolver("Suco de limão")
        limao = self.e.catalogo.resolver("Limão")
        self.e.catalogo.ligar(suco, "Limão")
        self.e.catalogo.apagar(limao)  # ligação não conta como uso
        self.assertEqual(self.e.catalogo.pode_usar(suco), [])


class TestListaECompras(Base):
    def test_lista_com_filtro_e_contagem(self):
        a = self.receita("Água gelada", ("", "a gosto", "Gelo"))
        self.receita("Sour", ("30", "ml", "Suco de limão"))
        self.receita("Sem nada")
        self.e.catalogo.definir_sempre_tem(self.e.catalogo.achar("Gelo"), True)
        estados = self.d.estados("drink")
        r = self.r.listar("drink", estados=estados)
        self.assertEqual(r["contagem"]["daPraFazer"], 1)
        por_nome = {i["nome"]: i["disponivel"] for i in r["itens"]}
        self.assertEqual(por_nome["Sour"], {"estado": "falta", "faltam": 1})
        self.assertEqual(por_nome["Sem nada"]["estado"], "vazia")
        so = self.r.listar("drink", estados=estados, so_da_pra_fazer=True)
        self.assertEqual([i["id"] for i in so["itens"]], [a])

    def test_por_o_que_falta_na_lista(self):
        rid = self.receita("Bolo", ("500", "g", "Farinha"), ("2", "xícara", "Açúcar"), ("", "a gosto", "Sal"),
                           ("3", "un", "Ovos"), tipo="comida")
        self.guardar("Farinha", 200, "g", "despensa")
        self.guardar("Ovos", 3, "un")
        self.c.adicionar("Sal")  # já está na lista: é pulado sem desfazer os outros
        entraram = self.c.adicionar_itens(self.d.que_faltam(rid))
        self.assertEqual(entraram, 2)
        itens = {i["nome"]: i for i in self.c.listar()["itens"]}
        self.assertEqual(itens["Farinha"]["texto"], "300 g")  # falta 300 g
        self.assertEqual(itens["Açúcar"]["texto"], "")        # xícara não é unidade do estoque
        self.assertIn("Sal", itens)
        self.assertNotIn("Ovos", itens)
        self.assertEqual(self.c.adicionar_itens(self.d.que_faltam(rid)), 0)  # de novo: nada repete

    def test_por_na_lista_pula_o_que_esta_pelo_minimo(self):
        rid = self.receita("Café", ("1", "un", "Café em pó"))
        cafe = self.e.catalogo.achar("Café em pó")
        self.c.definir_minimo(cafe, 1, "pacote")
        self.assertEqual(self.c.adicionar_itens(self.d.que_faltam(rid)), 0)


class TestMigracao(unittest.TestCase):
    def test_banco_novo_tem_tabela_e_coluna(self):
        e = base.estoque_vazio()
        try:
            cols = [c[1] for c in e.con.execute("PRAGMA table_info(catalogo)")]
            self.assertIn("sempre_tem", cols)
            a, b = e.catalogo.resolver("A"), e.catalogo.resolver("B")
            import sqlite3
            with self.assertRaises(sqlite3.IntegrityError):
                e.con.execute("INSERT INTO catalogo_pode_usar VALUES (?,?)", (a, a))
            e.con.execute("INSERT INTO catalogo_pode_usar VALUES (?,?)", (a, b))
        finally:
            base.fechar_tudo()
