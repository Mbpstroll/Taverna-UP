"""Etapa 3: "dá pra fazer", "falta X", itens ligados, "tenho sempre", "Pôr o que falta na lista" e "Fiz essa receita"."""
import unittest
from datetime import date, timedelta
from types import SimpleNamespace

from taverna.cozinha import Disponibilidade, Fazer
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
        self.f = Fazer(banco, self.d)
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


class TestFiz(Base):
    def qtd(self, entrada_id):
        return self.e.con.execute("SELECT quantidade FROM itens WHERE id=?", (entrada_id,)).fetchone()[0]

    def campos(self, plano, **trocas):
        """O que a tela manda: os campos do plano, com trocas por nome do item (primeira entrada)."""
        saidas = []
        for b in plano["blocos"]:
            for n, s in enumerate(b["saidas"]):
                sai = trocas[b["nome"]] if n == 0 and b["nome"] in trocas else s["sai"]
                saidas.append({"id": s["id"], "itemId": b["itemId"], "quantidade": sai, "unidade": s["unidade"]})
        return saidas

    def daqui(self, dias):
        return (date.today() + timedelta(days=dias)).isoformat()

    def test_tira_primeiro_o_que_vence_antes_e_converte(self):
        rid = self.receita("Vitamina", ("700", "ml", "Leite"), tipo="comida")
        sem_data = self.guardar("Leite", 1, "L")
        depois = self.guardar("Leite", 1, "L", validade=self.daqui(20))
        antes = self.guardar("Leite", 500, "ml", validade=self.daqui(2))
        vencido = self.guardar("Leite", 1, "L", validade=self.daqui(-1))
        plano = self.f.plano(rid)
        self.assertEqual([(s["id"], s["sai"], s["unidade"]) for s in plano["blocos"][0]["saidas"]],
                         [(antes, "500", "ml"), (depois, "200", "ml"), (sem_data, "0", "ml")])
        self.assertEqual(self.qtd(antes), 500)  # montar o plano não tira nada
        self.assertEqual(self.f.aplicar(self.campos(plano)), 1)
        self.assertEqual([self.qtd(i) for i in (antes, depois, sem_data, vencido)], [0, 0.8, 1, 1])  # zerada não é apagada

    def test_aberto_vence_antes(self):
        rid = self.receita("Copo", ("200", "ml", "Leite"), tipo="comida")
        self.guardar("Leite", 1, "L", validade=self.daqui(5))
        aberto = self.guardar("Leite", 1, "L", validade=self.daqui(60))
        self.e.abrir(aberto, 3)
        self.assertEqual(self.f.plano(rid)["blocos"][0]["saidas"][0]["id"], aberto)

    def test_a_gosto_e_unidade_que_nao_converte_vem_zero(self):
        rid = self.receita("Doce", ("2", "colher (sopa)", "Açúcar"), ("", "a gosto", "Sal"), tipo="comida")
        acucar = self.guardar("Açúcar", 1, "kg", "despensa")
        sal = self.guardar("Sal", 1, "kg", "despensa")
        plano = self.f.plano(rid)
        self.assertEqual([(b["saidas"][0]["sai"], b["saidas"][0]["unidade"]) for b in plano["blocos"]], [("0", "g")] * 2)
        with self.assertRaises(ValueError):
            self.f.aplicar(self.campos(plano))  # tudo zero: nada a tirar
        self.f.aplicar(self.campos(plano, **{"Açúcar": "30"}))
        self.assertEqual((self.qtd(acucar), self.qtd(sal)), (0.97, 1))

    def test_pouco_tira_o_que_tem(self):
        rid = self.receita("Shot", ("60", "ml", "Cachaça"))
        cachaca = self.guardar("Cachaça", 30, "ml", "despensa")
        plano = self.f.plano(rid)
        self.assertEqual(plano["blocos"][0]["aviso"], "tem menos do que a receita pede")
        self.f.aplicar(self.campos(plano))
        self.assertEqual(self.qtd(cachaca), 0)

    def test_mesmo_item_duas_vezes_e_ligado_nao_tiram_em_dobro(self):
        rid = self.receita("Dupla", ("1", "un", "Limão"), ("2", "un", "Limão"), ("30", "ml", "Suco de limão"))
        limao = self.guardar("Limão", 5, "un")
        self.e.catalogo.ligar(self.e.catalogo.achar("Suco de limão"), "Limão")
        plano = self.f.plano(rid)
        self.assertEqual(len(plano["blocos"]), 1)
        self.assertEqual(plano["blocos"][0]["pede"], "1 un + 2 un + 30 ml de Suco de limão")
        self.assertEqual([s["sai"] for s in plano["blocos"][0]["saidas"]], ["3"])
        self.f.aplicar(self.campos(plano))
        self.assertEqual(self.qtd(limao), 2)

    def test_ligado_que_converte_sai_do_item_ligado(self):
        rid = self.receita("Mingau", ("300", "ml", "Leite integral"), ("300", "ml", "Leite desnatado"), tipo="comida")
        leite = self.guardar("Leite", 500, "ml")
        for nome in ("Leite integral", "Leite desnatado"):
            self.e.catalogo.ligar(self.e.catalogo.achar(nome), "Leite")
        self.assertEqual(self.f.plano(rid)["blocos"][0]["saidas"][0]["sai"], "500")  # o que um usa não sobra pro outro
        self.f.aplicar(self.campos(self.f.plano(rid)))
        self.assertEqual(self.qtd(leite), 0)

    def test_tenho_sempre_botica_e_falta_nao_tiram(self):
        rid = self.receita("Chá", ("200", "ml", "Água"), ("1", "un", "Gengibre"), ("1", "un", "Mel"))
        agua = self.guardar("Água", 1, "L")
        gengibre = self.guardar("Gengibre", 2, "un", "botica")
        self.e.catalogo.definir_sempre_tem(self.e.catalogo.achar("Água"), True)
        plano = self.f.plano(rid)
        self.assertEqual(plano, {"blocos": [], "ficam": [{"nome": "Água", "texto": "tenho sempre"},
                                                         {"nome": "Gengibre", "texto": "não tem em casa"},
                                                         {"nome": "Mel", "texto": "não tem em casa"}]})
        with self.assertRaises(ValueError):  # nem forçando: botica nunca sai
            self.f.aplicar([{"id": gengibre, "itemId": self.e.catalogo.achar("Gengibre"), "quantidade": "1", "unidade": "un"}])
        self.assertEqual((self.qtd(agua), self.qtd(gengibre)), (1, 2))

    def test_tudo_ou_nada(self):
        rid = self.receita("Caipirinha", ("1", "un", "Limão"), ("60", "ml", "Cachaça"))
        limao = self.guardar("Limão", 3, "un")
        cachaca = self.guardar("Cachaça", 1, "L", "despensa")
        plano = self.f.plano(rid)
        for ruim in ("1001", "-1", "abc", "nan"):
            with self.assertRaises(ValueError, msg=ruim):
                self.f.aplicar(self.campos(plano, **{"Cachaça": ruim}))
            self.assertEqual((self.qtd(limao), self.qtd(cachaca)), (3, 1), ruim)
        self.e.mudar_quantidade(cachaca, -0.95)  # o estoque mudou com a tela aberta: 50 ml não dá pra 60
        with self.assertRaises(ValueError):
            self.f.aplicar(self.campos(plano))
        self.e.remover(cachaca)
        with self.assertRaises(ValueError):
            self.f.aplicar(self.campos(plano))
        self.assertEqual(self.qtd(limao), 3)

    def test_arredondamento_nao_deixa_resto(self):
        rid = self.receita("Terço", ("1/3", "un", "Limão"), ("5", "ml", "Baunilha"), tipo="comida")
        limao = self.guardar("Limão", 1 / 3, "un")
        baunilha = self.guardar("Baunilha", 1, "L", "despensa")
        self.f.aplicar(self.campos(self.f.plano(rid)))
        self.assertEqual((self.qtd(limao), self.qtd(baunilha)), (0, 0.995))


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
