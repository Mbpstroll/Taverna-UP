"""Abre a interface sem janela e confere os fluxos principais. Pula se não tiver PySide6."""
import os
import unittest

try:
    from ferramentas.janela import Janela
    from PySide6.QtCore import Qt
except ImportError:  # pragma: no cover
    Janela = None


@unittest.skipIf(Janela is None, "PySide6 não instalado")
class TestInterface(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.j = Janela()

    @classmethod
    def tearDownClass(cls):
        cls.j.fechar()

    def setUp(self):
        self.j.avisos_qml.clear()

    def test_abre_sem_avisos(self):
        for local in ("geladeira", "despensa", "botica"):
            self.j.abrir_estoque(local)
            self.j.objeto("ModalEstoque").close()
        self.j.abrir_quadro()
        self.j.objeto("ModalQuadro").close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_estado_do_cenario(self):
        estados = self.j.raiz.property("estados").toVariant() if hasattr(self.j.raiz.property("estados"), "toVariant") \
            else self.j.raiz.property("estados")
        self.assertEqual(estados["geladeira"]["status"], "vencido")
        self.assertEqual(estados["despensa"]["status"], "vencendo")

    def test_validade_com_barras_automaticas(self):
        self.j.abrir_estoque("despensa")
        from PySide6.QtCore import QMetaObject
        campo = self.j.por_nome("campoValidade")
        QMetaObject.invokeMethod(campo, "forceActiveFocus")
        self.j.processar()
        self.j.digitar("20122026")
        self.assertEqual(campo.property("text"), "20/12/2026")
        self.assertEqual(campo.property("iso"), "2026-12-20")
        self.j.objeto("ModalEstoque").close()

    def test_formulario_comeca_recolhido(self):
        self.j.abrir_estoque("botica")
        m = self.j.objeto("ModalEstoque")
        self.assertFalse(m.property("formAberto"))
        self.assertTrue(self.j.por_nome("botaoGuardarNovoBotica").property("visible"))
        self.j.abrir_formulario()
        self.assertTrue(m.property("formAberto"))
        self.assertFalse(self.j.por_nome("botaoGuardarNovoBotica").property("visible"))
        self.j.abrir_estoque("botica")  # abrir de novo começa recolhido
        self.assertFalse(m.property("formAberto"))
        m.close()

    def test_aviso_nao_empurra_o_botao_guardar(self):
        from PySide6.QtCore import QPointF
        for local, nome in (("despensa", "botaoGuardarNovo"), ("botica", "botaoGuardarNovoBotica")):
            self.j.abrir_estoque(local)
            m = self.j.objeto("ModalEstoque")
            self.j.esperar(0.4)
            botao = self.j.por_nome(nome)
            fundo = m.property("contentItem")
            antes = botao.mapToItem(fundo, QPointF(0, 0)).x()
            m.setProperty("aviso", "Vodka com um nome bem comprido atualizado.")
            self.j.processar()
            self.assertTrue(self.j.por_nome("avisoFlutuante").property("visible"))
            depois = botao.mapToItem(fundo, QPointF(0, 0)).x()
            self.assertEqual(antes, depois)
            self.assertLessEqual(depois + botao.width(), fundo.width())
            m.setProperty("aviso", "")
            m.close()
            self.j.esperar(0.4)

    def test_mais_menos_durante_edicao_atualiza_o_formulario(self):
        from PySide6.QtCore import QMetaObject, Q_ARG
        self.j.abrir_estoque("despensa")
        m = self.j.objeto("ModalEstoque")
        item = [i for i in self.j.estoque.itens("despensa") if i["nome"] == "Arroz"][0]
        form = self.j.objeto("FormularioItem")
        m.setProperty("formAberto", True)
        QMetaObject.invokeMethod(form, "editar", Q_ARG("QVariant", item))
        self.j.processar()
        self.j.pontes[0].mudarQuantidade(item["id"], 2)
        self.j.processar()
        self.assertEqual(self.j.por_nome("campoQtd").property("text"), "7")  # 5 + 2
        m.close()

    def test_busca_e_nomes_continuam_depois_de_filtros_e_quantidade(self):
        """Pedido do Miguel (v0.2.12): o campo Buscar e os nomes não podem sumir."""
        self.j.abrir_estoque("geladeira")
        self.j.visao("lista")
        m = self.j.objeto("ModalEstoque")
        filtros = self.j.objeto("BarraFiltros")
        for filtro in ("vencido", "vencendo", "ok", "todos"):
            filtros.setProperty("filtro", filtro)
            self.j.processar()
        for item in self.j.estoque.itens("geladeira"):
            self.j.pontes[0].mudarQuantidade(item["id"], 1)
            self.j.pontes[0].mudarQuantidade(item["id"], -1)
        self.j.processar()
        visiveis = [o for o in self.j.todos_itens() if o.isVisible()]
        busca = [o for o in visiveis if o.property("placeholderText") == "Buscar…"]
        self.assertTrue(busca and busca[0].width() > 100)
        nomes = [o for o in visiveis if o.objectName() == "nomeItem"]
        self.assertEqual(len(nomes), 5)
        self.assertTrue(all(n.width() >= n.implicitWidth() for n in nomes), "nome cortado")
        m.close()

    def test_nomes_da_botica_inteiros(self):
        self.j.abrir_estoque("botica")
        self.j.visao("lista")
        nomes = [o for o in self.j.todos_itens() if o.isVisible() and o.objectName() == "nomeItem"]
        self.assertTrue(nomes)
        self.assertTrue(all(n.width() >= n.implicitWidth() for n in nomes), "nome cortado")
        self.j.objeto("ModalEstoque").close()

    def test_visao_comeca_em_blocos_e_e_separada_por_local(self):
        m = self.j.objeto("ModalEstoque")
        m.setProperty("visoes", {"geladeira": "blocos", "despensa": "blocos", "botica": "blocos"})  # padrão do app
        self.j.abrir_estoque("geladeira")
        self.assertEqual(m.property("visao"), "blocos")
        self.j.visao("lista")
        self.j.abrir_estoque("despensa")
        self.assertEqual(m.property("visao"), "blocos")  # mudar a geladeira não muda a despensa
        self.j.abrir_estoque("geladeira")
        self.assertEqual(m.property("visao"), "lista")
        self.j.visao("blocos")
        m.close()

    def test_visao_em_blocos(self):
        self.j.abrir_estoque("botica")
        self.j.visao("blocos")
        visiveis = [o for o in self.j.todos_itens() if o.isVisible()]
        cartoes = [o for o in visiveis if o.objectName() == "nomeCartao"]
        self.assertEqual(len(cartoes), len(self.j.estoque.itens("botica")))
        self.assertFalse([o for o in visiveis if o.objectName() == "nomeItem"])  # a lista some
        caixas = [o for o in visiveis if o.objectName() == "caixaQuantidade"]
        self.assertEqual(len(caixas), len(cartoes))
        self.j.visao("lista")
        self.assertTrue([o for o in self.j.todos_itens() if o.isVisible() and o.objectName() == "nomeItem"])
        self.j.objeto("ModalEstoque").close()

    def test_quantidade_em_destaque(self):
        self.j.abrir_estoque("despensa")
        self.j.visao("lista")
        caixas = [o for o in self.j.todos_itens() if o.objectName() == "caixaQuantidade" and o.isVisible()]
        self.assertEqual(len(caixas), len(self.j.estoque.itens("despensa")))
        self.j.objeto("ModalEstoque").close()

    def test_cadastro_com_sugestao(self):
        self.j.abrir_estoque("geladeira")
        self.j.abrir_formulario()
        self.j.digitar("requ")
        self.j.tecla(Qt.Key_Tab)        # aceita "Requeijão" e vai pra quantidade
        self.j.digitar("2")
        self.j.tecla(Qt.Key_Return)     # guarda
        nomes = {i["nome"]: i for i in self.j.estoque.itens("geladeira")}
        self.assertIn("Requeijão", nomes)
        self.assertEqual(nomes["Requeijão"]["quantidade"], 2)
        self.assertEqual(nomes["Requeijão"]["categoria"], "Laticínios")
        lista = self.j.objeto("ModalEstoque").property("dados")
        lista = lista.toVariant() if hasattr(lista, "toVariant") else lista
        self.assertEqual(lista["contagem"]["total"], 6)
        self.j.objeto("ModalEstoque").close()
        self.assertEqual(self.j.avisos_qml, [])


    def test_botica_cadastra_remedio_do_catalogo(self):
        if not self.j.remedios.disponivel:
            self.skipTest("catálogo de remédios não gerado")
        self.j.abrir_estoque("botica")
        self.j.abrir_formulario()
        self.j.digitar("novalg")
        self.j.tecla(Qt.Key_Tab)        # aceita "Novalgina" (vem do catálogo) e vai pra quantidade
        seletor = self.j.por_nome("seletorApresentacao")
        modelo = seletor.property("model")
        modelo = modelo.toVariant() if hasattr(modelo, "toVariant") else modelo
        self.assertEqual(modelo[0], "Não informar")
        self.assertGreater(len(modelo), 1)
        seletor.setProperty("currentIndex", 1)
        self.j.processar()
        self.j.digitar("1")
        self.j.tecla(Qt.Key_Return)
        nomes = {i["nome"]: i for i in self.j.estoque.itens("botica")}
        self.assertIn("Novalgina", nomes)
        self.assertEqual(nomes["Novalgina"]["principio"], "Dipirona Monoidratada")
        self.assertEqual(nomes["Novalgina"]["apresentacao"], modelo[1])
        self.j.objeto("ModalEstoque").close()
        self.assertEqual(self.j.avisos_qml, [])

    def test_receitas_abrem_sem_avisos(self):
        for tipo in ("drink", "comida"):
            for modo in ("lista", "importar", "editor"):
                m = self.j.abrir_receitas(tipo, modo)
                m.close()
                self.j.processar()
        m = self.j.abrir_receitas("drink", "detalhe", 1)
        m.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_importar_pela_tela(self):
        ponte = self.j.pontes[2]
        terminou = []
        ponte.buscaTerminada.connect(lambda lista: terminou.append(lista))
        m = self.j.abrir_receitas("comida", "importar")
        ponte.buscarOnline("comida", "arrabiata")
        self.j.esperar_ate(lambda: terminou)
        importadas = []
        ponte.importada.connect(lambda rid: importadas.append(rid))
        ponte.importar("comida", 0)
        self.j.esperar_ate(lambda: importadas)
        rec = self.j.receitas.obter(importadas[0])
        self.assertEqual(rec["nome"], "Spicy Arrabiata Penne")
        self.assertEqual(rec["preparo"], "")
        self.assertEqual(rec["fonteNome"], "TheMealDB")
        m.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_editar_preparo_pela_tela(self):
        m = self.j.abrir_receitas("drink", "editor", 3)  # Negroni, sem preparo
        from PySide6.QtCore import QObject
        editor = [o for o in m.findChildren(QObject) if o.metaObject().className().startswith("EditorReceita")][0]
        area = [o for o in editor.findChildren(QObject) if o.metaObject().className().startswith("AreaTexto")][0]
        area.setProperty("text", "Mexa com gelo e coe.")
        from PySide6.QtCore import QMetaObject
        QMetaObject.invokeMethod(editor, "salvar")
        self.j.processar()
        self.assertEqual(self.j.receitas.obter(3)["preparo"], "Mexa com gelo e coe.")
        self.assertEqual(m.property("modo"), "detalhe")
        m.close()

    def test_categorias_pela_tela(self):
        """B-27: criar categoria na tela de gerenciar e marcar até 3 no editor."""
        from PySide6.QtCore import QMetaObject, QObject, Q_ARG

        def lista(v):
            return v.toVariant() if hasattr(v, "toVariant") else v

        m = self.j.abrir_receitas("drink")
        m.setProperty("modo", "categorias")
        self.j.processar()
        g = self.j.por_nome("gerenciarCategorias")
        self.assertTrue(g.property("visible"))
        self.j.por_nome("campoCriarCategoria").setProperty("text", "Tropicais")
        QMetaObject.invokeMethod(g, "criar")
        self.j.processar()
        cats = {c["nome"]: c["id"] for c in self.j.receitas.categorias.listar("drink")}
        self.assertIn("Tropicais", cats)
        self.assertEqual(len(lista(g.property("lista"))), len(cats))
        m.close()

        m = self.j.abrir_receitas("drink", "editor", 3)  # Negroni: Com álcool
        ec = self.j.por_nome("escolherCategorias")
        self.assertEqual(lista(ec.property("selecionadas")), [cats["Com álcool"]])
        for cid in (cats["Tropicais"], cats["Sem álcool"]):
            QMetaObject.invokeMethod(ec, "alternar", Q_ARG("QVariant", cid))
        self.j.processar()
        self.assertEqual(len(lista(ec.property("selecionadas"))), 3)
        extra = self.j.receitas.categorias.criar("drink", "Festa")
        QMetaObject.invokeMethod(ec, "alternar", Q_ARG("QVariant", extra))  # a quarta não entra
        self.assertEqual(len(lista(ec.property("selecionadas"))), 3)
        editor = [o for o in m.findChildren(QObject) if o.metaObject().className().startswith("EditorReceita")][0]
        QMetaObject.invokeMethod(editor, "salvar")
        self.j.processar()
        self.assertEqual(self.j.receitas.obter(3)["categorias"], ["Com álcool", "Tropicais", "Sem álcool"])
        m.close()
        # deixa como estava pros outros testes
        self.j.receitas.salvar(dict(self.j.receitas.obter(3), categorias=[cats["Com álcool"]]))
        self.j.receitas.categorias.apagar(cats["Tropicais"])
        self.j.receitas.categorias.apagar(extra)
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_ingredientes_em_blocos_e_em_lista(self):
        """Editor de receita: ingredientes em blocos (padrão) ou em lista, sem perder o que foi digitado."""
        from PySide6.QtCore import QMetaObject, QObject, Q_ARG

        def classes(m, nome):
            return [o for o in self.j.todos_itens() if o.metaObject().className().startswith(nome)]

        m = self.j.abrir_receitas("drink", "editor", 1)  # Caipirinha: 4 ingredientes
        ie = self.j.por_nome("ingredientesEditor")
        ie.setProperty("visao", "blocos")  # padrão do app
        self.j.processar()
        n = len(self.j.receitas.obter(1)["ingredientes"])
        self.assertEqual(len(classes(m, "BlocoEditarIngrediente")), n)
        self.assertFalse(classes(m, "LinhaIngrediente"))
        # adicionar pelo bloco "+ Ingrediente" e digitar
        QMetaObject.invokeMethod(ie, "novo")
        self.j.processar()
        blocos = classes(m, "BlocoEditarIngrediente")
        self.assertEqual(len(blocos), n + 1)
        blocos[-1].setProperty("nome", "Hortelã")
        blocos[-1].setProperty("quantidade", "5")
        blocos[-1].setProperty("unidade", "folhas")
        # troca pra lista: o que foi digitado continua lá
        QMetaObject.invokeMethod(ie, "mudarVisao", Q_ARG("QVariant", "lista"))
        self.j.processar()
        self.assertFalse(classes(m, "BlocoEditarIngrediente"))
        linhas = classes(m, "LinhaIngrediente")
        self.assertEqual(len(linhas), n + 1)
        self.assertEqual(linhas[-1].property("nome"), "Hortelã")
        editor = [o for o in m.findChildren(QObject) if o.metaObject().className().startswith("EditorReceita")][0]
        QMetaObject.invokeMethod(editor, "salvar")
        self.j.processar()
        ings = self.j.receitas.obter(1)["ingredientes"]
        self.assertEqual(ings[-1]["nome"], "Hortelã")
        m.close()
        # volta como estava
        dados = self.j.receitas.obter(1)
        dados["ingredientes"] = [dict(nome=i["nome"], quantidade=i["qtdEditavel"], unidade=i["unidade"]) for i in ings[:-1]]
        dados["foto"] = self.j.pontes[2].nomeFoto(1)
        self.j.receitas.salvar(dados)
        ie.setProperty("visao", "blocos")
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_livro_abre_sem_avisos(self):
        from PySide6.QtCore import QMetaObject, Q_ARG
        m = self.j.objeto("ModalLivro")
        QMetaObject.invokeMethod(m, "abrir")
        self.j.processar()
        QMetaObject.invokeMethod(m, "abrirItem", Q_ARG("QVariant", self.j.catalogo.achar("Limão")))
        self.j.processar()
        m.setProperty("modo", "juntar")
        self.j.processar()
        m.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_renomear_no_livro_atualiza_o_estoque_aberto(self):
        self.j.abrir_estoque("despensa")
        item = self.j.catalogo.achar("Arroz")
        self.assertTrue(self.j.pontes[3].renomear(item, "Arroz agulhinha")["ok"])
        self.j.processar()
        dados = self.j.objeto("ModalEstoque").property("dados")
        dados = dados.toVariant() if hasattr(dados, "toVariant") else dados
        self.assertIn("Arroz agulhinha", [i["nome"] for i in dados["itens"]])
        self.j.objeto("ModalEstoque").close()
        self.assertEqual(self.j.avisos_qml, [])

    def test_relatorio_boticario_no_quadro(self):
        """B-24: aparece no começo do mês e some ao marcar "Visto"."""
        from datetime import date, timedelta
        from unittest import mock
        from taverna.estoque import relatorio
        hoje = date.today().replace(day=2)
        item = self.j.estoque.adicionar("Loratadina", "Remédios", 1, "caixa", "botica",
                                        (hoje + timedelta(days=20)).isoformat())
        try:
            with mock.patch.object(relatorio, "hoje_", return_value=hoje):
                self.j.abrir_quadro()
                rel = self.j.por_nome("relatorioBoticario")
                self.assertTrue(rel.property("visible"))
                nomes = [i["nome"] for i in rel.property("vencem").toVariant()] \
                    if hasattr(rel.property("vencem"), "toVariant") else [i["nome"] for i in rel.property("vencem")]
                self.assertIn("Loratadina", nomes)
                self.j.por_nome("botaoRelatorioVisto").clicked.emit()
                self.j.processar()
                self.assertFalse(rel.property("visible"))
                self.j.objeto("ModalQuadro").close()
        finally:
            self.j.estoque.remover(item)
            self.j.estoque.con.execute("DELETE FROM meta WHERE chave=?", (relatorio.CHAVE_VISTO,))
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    # ---------- B-02 e listas salvas: lista de compras ----------
    def _v(self, valor):
        return valor.toVariant() if hasattr(valor, "toVariant") else valor

    def test_quadro_so_mostra_o_resumo_das_listas(self):
        self.j.abrir_quadro()
        q = self.j.objeto("ModalQuadro")
        abertas = self._v(q.property("listasAbertas"))
        self.assertEqual([(l["nome"], l["resumo"]) for l in abertas],
                         [("Faltando em casa", "3 itens"), ("Churrasco de sábado", "0 de 3 comprados")])
        self.assertIn("3 faltando em casa", q.property("subtitulo"))
        # sem campo nem botão de lista no quadro
        self.assertEqual([o for o in self.j.todos_itens() if o.objectName() in ("campoCompra", "comprei_Fermento")], [])
        q.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def _abrir_cesta(self, nome_lista=None):
        m = self.j.objeto("ModalListas")
        from PySide6.QtCore import QMetaObject
        QMetaObject.invokeMethod(m, "abrir")
        self.j.processar(3)
        if nome_lista:
            lista_id = [l["id"] for l in self.j.listas.abertas() + self.j.listas.historico() if l["nome"] == nome_lista][0]
            m.setProperty("listaAberta", lista_id)
            self.j.processar(3)
        return m

    def _botao(self, nome):
        return [o for o in self.j.todos_itens() if o.objectName() == nome and o.property("visible")][0]

    def test_cesta_no_cenario(self):
        import json
        with open(os.path.join(os.path.dirname(__file__), "..", "assets", "scene", "hotspots.json"), encoding="utf-8") as f:
            hotspots = {h["id"]: h for h in json.load(f)["hotspots"]}
        self.assertEqual(hotspots["cesta"]["action"], "listas")
        estados = self._v(self.j.objeto("Cenario").property("estados"))
        self.assertEqual(estados["cesta"]["status"], "vencendo")  # tem coisa faltando em casa: pulsa
        self.assertEqual(estados["cesta"]["contagem"], 3)

    def test_cesta_criar_lista_por_item_e_retirar_tudo_apaga(self):
        m = self._abrir_cesta()
        self.j.por_nome("campoNovaLista").setProperty("text", "Festa")
        self.j.por_nome("botaoNovaLista").clicked.emit()
        self.j.processar(3)
        festa = m.property("listaAberta")
        self.assertNotEqual(festa, 0)
        self.j.por_nome("campoItemLista").setProperty("text", "Guaraná")
        self._botao("botaoPorNaListaSalva").clicked.emit()
        self.j.processar(3)
        self.assertEqual([i["nome"] for i in self.j.listas.itens(festa)["pendentes"]], ["Guaraná"])
        self._botao("retirar_Guaraná").clicked.emit()
        self.j.processar(3)
        self.assertEqual(m.property("listaAberta"), 0)   # foi apagada: volta pras listas
        self.assertIn("foi apagada", m.property("aviso"))
        self.assertNotIn("Festa", [l["nome"] for l in self.j.listas.abertas()])
        self.j.catalogo.apagar(self.j.catalogo.achar("Guaraná"))
        m.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_cesta_comprei_risca_e_conclui_com_desfazer(self):
        lista = self.j.listas.criar("Rapidinha")
        self.j.listas.adicionar(lista, "Biscoito", "1", "pacote")
        self.j.listas.adicionar(lista, "Arroz", "1", "kg")
        m = self._abrir_cesta("Rapidinha")
        try:
            self._botao("comprei_Biscoito").clicked.emit()
            self.j.processar(3)
            det = self.j.objeto("DetalheLista")
            self.assertEqual([i["nome"] for i in self._v(det.property("dados"))["comprados"]], ["Biscoito"])
            self.assertTrue(self._botao("desfazer_Biscoito").property("visible"))
            self._botao("comprei_Arroz").clicked.emit()  # o último: vai pro histórico
            self.j.processar(3)
            self.assertEqual(det.property("mensagem"), "Lista concluída! Foi pro histórico.")
            self.assertTrue(self._botao("desfazerConclusao").property("visible"))
            self.assertIn("Rapidinha", [l["nome"] for l in self.j.listas.historico()])
            antes = len([i for i in self.j.estoque.itens("despensa") if i["nome"] == "Arroz"])
            self._botao("desfazerConclusao").clicked.emit()
            self.j.processar(3)
            self.assertIn("Rapidinha", [l["nome"] for l in self.j.listas.abertas()])
            self.assertEqual(len([i for i in self.j.estoque.itens("despensa") if i["nome"] == "Arroz"]), antes - 1)
        finally:
            for i in self.j.estoque.itens("despensa"):
                if i["nome"] == "Biscoito" and i["status"] == "conferir":
                    self.j.estoque.remover(i["id"])
            self.j.listas.apagar(lista)
            m.close()
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_cesta_mandar_da_faltando_em_casa_pra_lista(self):
        m = self._abrir_cesta("Faltando em casa")
        churrasco = [l["id"] for l in self.j.listas.abertas() if l["nome"] == "Churrasco de sábado"][0]
        det = self.j.objeto("DetalheLista")
        self.assertEqual([l["nome"] for l in self._v(det.property("outrasListas"))], ["Churrasco de sábado"])
        self.assertFalse(self._botao("retirar_Fermento") is None)
        linha = [o for o in self.j.todos_itens() if o.objectName() == "mandar_Fermento"][0].parentItem().parentItem()
        linha.mandar.emit(churrasco)
        self.j.processar(3)
        try:
            self.assertIn("Fermento", [i["nome"] for i in self.j.listas.itens(churrasco)["pendentes"]])
            self.assertIn("Fermento", [i["nome"] for i in self.j.listas.itens(self.j.listas.fixa_id())["pendentes"]])
        finally:
            fermento = [i for i in self.j.listas.itens(churrasco)["pendentes"] if i["nome"] == "Fermento"][0]
            self.j.listas.retirar(fermento["linhaId"])
            m.close()
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_cesta_usar_de_novo(self):
        lista = self.j.listas.criar("Antiga")
        self.j.listas.adicionar(lista, "Arroz", "1", "kg")
        linha = self.j.listas.itens(lista)["pendentes"][0]["linhaId"]
        self.j.listas.comprei(linha, self.j.estoque)
        self.j.pontes[7].dadosMudaram.emit()
        m = self._abrir_cesta()
        try:
            self._botao("usarDeNovo_Antiga").clicked.emit()
            self.j.processar(3)
            nova = m.property("listaAberta")
            dados = self.j.listas.itens(nova)
            self.assertTrue(dados["lista"]["nome"].startswith("Antiga "))
            self.assertEqual([i["nome"] for i in dados["pendentes"]], ["Arroz"])
        finally:
            for l in self.j.listas.abertas() + self.j.listas.historico():
                if l["nome"].startswith("Antiga"):
                    self.j.listas.apagar(l["id"])
            self.j.estoque.remover([i for i in self.j.estoque.itens("despensa")
                                    if i["nome"] == "Arroz" and i["status"] == "conferir"][0]["id"])
            m.close()
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_formulario_nao_tem_validade(self):
        self.j.abrir_estoque("despensa")
        self.j.abrir_formulario()
        form = self.j.objeto("FormularioItem")
        chip = self.j.por_nome("chipNaoTemValidade")
        self.assertTrue(chip.property("visible"))
        self.j.digitar("Sal grosso")
        chip.clicked.emit()
        self.j.processar()
        from PySide6.QtCore import QMetaObject
        QMetaObject.invokeMethod(form, "salvar")
        self.j.processar()
        try:
            sal = [i for i in self.j.estoque.itens("despensa") if i["nome"] == "Sal grosso"][0]
            self.assertEqual(sal["status"], "sem")
            self.assertTrue(sal["semValidade"])
            self.assertFalse(form.property("semValidade"))  # limpou pro próximo
        finally:
            for i in self.j.estoque.itens("despensa"):
                if i["nome"] == "Sal grosso":
                    self.j.estoque.remover(i["id"])
            self.j.objeto("ModalEstoque").close()
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_sempre_ter_no_livro(self):
        from PySide6.QtCore import QMetaObject, Q_ARG
        livro = self.j.objeto("ModalLivro")
        cafe = self.j.catalogo.resolver("Café")
        self.j.catalogo.con.commit()
        QMetaObject.invokeMethod(livro, "abrir")
        QMetaObject.invokeMethod(livro, "abrirItem", Q_ARG("QVariant", cafe))
        self.j.processar()
        self.j.por_nome("campoMinimo").setProperty("text", "2")
        self.j.por_nome("salvarMinimo").clicked.emit()
        self.j.processar()
        try:
            self.assertEqual(self.j.compras.situacao(cafe)["minimo"], 2)
            self.assertIn("Café", [i["nome"] for i in self.j.compras.listar()["itens"]])
        finally:
            self.j.compras.definir_minimo(cafe, "", "")
            livro.close()
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    # ---------- B-04: busca rápida ----------
    def test_busca_rapida_ctrl_k(self):
        self.j.busca_rapida("dipi")
        b = self.j.objeto("BuscaRapida")
        self.assertTrue(b.property("visible"))
        # Dipirona pelo nome primeiro; os outros vêm depois, pelo princípio ativo
        self.assertEqual([r["nome"] for r in self._v(b.property("resultados"))][0], "Dipirona")
        from PySide6.QtCore import Qt
        self.j.tecla(Qt.Key_Return)
        self.j.esperar(0.3)  # animação de saída da busca
        m = self.j.objeto("ModalEstoque")
        self.assertFalse(b.property("visible"))
        self.assertTrue(m.property("visible"))
        self.assertEqual(m.property("local"), "botica")
        dipirona = [i["id"] for i in self.j.estoque.itens("botica") if i["nome"] == "Dipirona"][0]
        self.assertEqual(m.property("destacarId"), dipirona)
        nomes = [i["nome"] for i in self._v(m.property("dados"))["itens"]]
        # abre já filtrado pelo nome (a busca da botica também acha pelo princípio ativo, ex: Dorflex)
        self.assertEqual(nomes[0], "Dipirona")
        self.assertNotIn("Colírio Lacrifilm", nomes)
        m.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_busca_rapida_por_cima_de_outro_modal(self):
        self.j.abrir_quadro()
        self.j.busca_rapida("arroz")
        from PySide6.QtCore import Qt
        self.j.tecla(Qt.Key_Return)
        self.j.esperar(0.4)  # deixa a animação de saída do quadro terminar
        self.assertFalse(self.j.objeto("ModalQuadro").property("visible"))
        m = self.j.objeto("ModalEstoque")
        self.assertEqual(m.property("local"), "despensa")
        m.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    # ---------- Etapa 3 (v0.3.0): dá pra fazer / falta ----------
    def _com_estoque_da_caipirinha(self):
        antes = {i["id"] for i in self.j.estoque.itens()}
        self.j.estoque_pra_caipirinha()

        def desfazer():
            for i in self.j.estoque.itens():
                if i["id"] not in antes:
                    self.j.estoque.remover(i["id"])
            for nome in ("Gelo", "Água"):
                self.j.catalogo.definir_sempre_tem(self.j.catalogo.achar(nome), False)
            self.j.compras.con.execute("DELETE FROM lista_itens WHERE item_id IN (SELECT id FROM catalogo WHERE nome='Cachaça')")
            self.j.compras.con.commit()
            self.j.pontes[0].dadosMudaram.emit()
            self.j.processar()
        self.addCleanup(desfazer)

    def test_lista_de_receitas_com_selo_e_filtro(self):
        self._com_estoque_da_caipirinha()
        self.j.abrir_receitas("drink")
        painel = self.j.objeto("PainelLista")
        dados = self._v(painel.property("dados"))
        disp = {i["nome"]: i["disponivel"]["estado"] for i in dados["itens"]}
        self.assertEqual(disp, {"Caipirinha": "falta", "Limonada suíça": "da", "Negroni": "falta"})
        self.assertEqual(dados["contagem"]["daPraFazer"], 1)
        painel.setProperty("soDaPraFazer", True)
        self.j.processar()
        self.assertEqual([i["nome"] for i in self._v(painel.property("dados"))["itens"]], ["Limonada suíça"])
        painel.setProperty("soDaPraFazer", False)
        self.j.objeto("ModalReceitas").close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_receita_aberta_marca_cada_ingrediente_e_poe_na_lista(self):
        self._com_estoque_da_caipirinha()
        self.j.abrir_receitas("drink", "detalhe", 1)
        d = self.j.objeto("DetalheReceita")
        disp = self._v(d.property("disp"))
        self.assertEqual([i["estado"] for i in disp["ingredientes"]], ["tem", "confira", "pouco", "tem"])
        botao = [o for o in self.j.todos_itens() if o.objectName() == "botaoPorNaLista" and o.property("visible")][0]
        botao.clicked.emit()  # abre a escolha da lista, com a última escolhida marcada
        self.j.processar()
        menu = self.j.objeto("EscolherLista")
        self.assertTrue(menu.property("visible"))
        opcoes = [o["nome"] for o in self._v(menu.property("opcoes"))]
        self.assertEqual(opcoes, ["Faltando em casa", "Churrasco de sábado"])
        self.assertEqual(menu.property("ultima"), self.j.listas.fixa_id())
        # escolhe a "Churrasco de sábado": vira a última escolhida
        churrasco = self._v(menu.property("opcoes"))[1]["id"]
        menu.escolhida.emit(churrasco, "Churrasco de sábado")
        self.j.processar()
        try:
            self.assertEqual(d.property("mensagem"), "1 item em \"Churrasco de sábado\".")
            cachaca = [i for i in self.j.listas.itens(churrasco)["pendentes"] if i["nome"] == "Cachaça"][0]
            self.assertEqual(cachaca["texto"], "30 ml")
            self.assertEqual(self.j.listas.ultima_escolhida(), churrasco)
        finally:
            self.j.listas.lembrar_escolhida(self.j.listas.fixa_id())
        # guardou cachaça: a receita aberta se atualiza sozinha
        self.j.pontes[0].salvar({"nome": "Cachaça", "categoria": "Bebidas", "quantidade": "1", "unidade": "L",
                                 "local": "despensa", "validade": ""})
        self.j.processar()
        self.assertEqual(self._v(d.property("disp"))["estado"], "da")
        self.j.objeto("ModalReceitas").close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_fiz_essa_receita(self):
        self._com_estoque_da_caipirinha()
        self.j.abrir_receitas("drink", "detalhe", 1)
        modal, fiz = self.j.objeto("ModalReceitas"), self.j.por_nome("fizReceita")
        self.j.por_nome("botaoFiz").clicked.emit()
        self.j.processar()
        self.assertEqual(modal.property("modo"), "fiz")
        entradas = {i["nome"]: i for i in self.j.estoque.itens() if i["nome"] in ("Limão", "Açúcar", "Cachaça")}
        campo = {n: [o for o in self.j.todos_itens() if o.objectName() == f"campoSai_{i['id']}"][0] for n, i in entradas.items()}
        self.assertEqual({n: c.property("text") for n, c in campo.items()}, {"Limão": "1", "Açúcar": "0", "Cachaça": "30"})

        def agora():
            return {i["nome"]: i["quantidade"] for i in self.j.estoque.itens() if i["nome"] in entradas}
        campo["Cachaça"].setProperty("text", "31")  # mais do que tem: avisa e não tira nada
        self.j.por_nome("botaoConfirmarFiz").clicked.emit()
        self.j.processar()
        self.assertIn("só tem 30 ml", fiz.property("mensagem"))
        self.assertEqual(agora(), {"Limão": 4, "Açúcar": 1, "Cachaça": 30})
        campo["Cachaça"].setProperty("text", "20")
        campo["Açúcar"].setProperty("text", "25")
        self.j.por_nome("botaoConfirmarFiz").clicked.emit()
        self.j.processar()
        self.assertEqual(agora(), {"Limão": 3, "Açúcar": 0.975, "Cachaça": 10})
        self.assertEqual(modal.property("modo"), "detalhe")
        d = self.j.objeto("DetalheReceita")
        self.assertEqual(d.property("mensagem"), "Feito! 3 itens saíram do estoque.")
        self.assertEqual(self._v(d.property("disp"))["ingredientes"][2]["texto"], "tem 10 de 60 ml")  # já se atualizou
        # abrir de novo começa do plano novo, sem sobra do que foi digitado antes
        self.j.por_nome("botaoFiz").clicked.emit()
        self.j.processar()
        novo = [o for o in self.j.todos_itens() if o.objectName() == f"campoSai_{entradas['Cachaça']['id']}"][0]
        self.assertEqual(novo.property("text"), "10")
        modal.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_livro_tenho_sempre_e_pode_usar(self):
        from PySide6.QtCore import QMetaObject, Q_ARG
        livro = self.j.objeto("ModalLivro")
        suco = self.j.catalogo.resolver("Suco de limão")
        self.j.catalogo.con.commit()
        QMetaObject.invokeMethod(livro, "abrir")
        QMetaObject.invokeMethod(livro, "abrirItem", Q_ARG("QVariant", suco))
        self.j.processar()
        try:
            self.j.por_nome("chipSempreTem").clicked.emit()
            self.j.processar()
            self.assertTrue(self.j.catalogo.obter(suco)["sempreTem"])
            self.j.por_nome("campoPodeUsar").setProperty("text", "Limão")
            self.j.por_nome("botaoLigar").clicked.emit()
            self.j.processar()
            self.assertEqual([i["nome"] for i in self.j.catalogo.pode_usar(suco)], ["Limão"])
            self.assertEqual(self.j.por_nome("campoPodeUsar").property("text"), "")
        finally:
            self.j.catalogo.definir_sempre_tem(suco, False)
            self.j.catalogo.desligar(suco, self.j.catalogo.achar("Limão"))
            livro.close()
            self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])


if __name__ == "__main__":
    unittest.main()
