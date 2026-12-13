"""Abre a interface sem janela e confere os fluxos principais. Pula se não tiver PySide6."""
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

    # ---------- B-02: lista de compras ----------
    def _v(self, valor):
        return valor.toVariant() if hasattr(valor, "toVariant") else valor

    def test_lista_de_compras_no_quadro(self):
        self.j.abrir_quadro()
        q = self.j.objeto("ModalQuadro")
        nomes = [i["nome"] for i in self._v(q.property("paraComprar"))]
        self.assertEqual(nomes[:2], ["Leite", "Ovos"])  # abaixo do mínimo primeiro
        self.assertIn("Fermento", nomes)                 # posto à mão
        self.assertIn("na lista de compras", q.property("subtitulo"))
        q.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_por_na_lista_pela_tela(self):
        self.j.abrir_quadro()
        q = self.j.objeto("ModalQuadro")
        campo = self.j.por_nome("campoCompra")
        campo.setProperty("text", "Sabão em pó")
        self.j.por_nome("botaoPorNaLista").clicked.emit()
        self.j.processar()
        self.assertIn("Sabão em pó", [i["nome"] for i in self._v(q.property("paraComprar"))])
        self.assertEqual(campo.property("text"), "")
        self.j.compras.comprei(self.j.catalogo.achar("Sabão em pó"))
        q.close()
        self.j.processar()
        self.assertEqual(self.j.avisos_qml, [])

    def test_guardar_da_lista_abre_o_cadastro_preenchido(self):
        self.j.abrir_quadro()
        self.j.processar(4)
        botao = [o for o in self.j.todos_itens() if o.objectName() == "guardar_Fermento"][0]  # Repeater: fora do findChildren
        botao.clicked.emit()
        self.j.processar(6)
        m = self.j.objeto("ModalEstoque")
        self.assertTrue(m.property("visible"))
        self.assertEqual(m.property("local"), "despensa")
        self.assertTrue(m.property("formAberto"))
        nome = [o for o in self.j.todos_itens(m.property("contentItem"))
                if o.metaObject().className().startswith("CampoItem")][0]
        self.assertEqual(nome.property("text"), "Fermento")
        self.assertEqual(self.j.por_nome("campoValidade").property("activeFocus"), True)
        m.close()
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
            self.j.compras.con.execute("DELETE FROM compras WHERE item_id IN (SELECT id FROM catalogo WHERE nome='Cachaça')")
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
        botao.clicked.emit()
        self.j.processar()
        self.assertEqual(d.property("mensagem"), "1 item na lista de compras.")
        cachaca = [i for i in self.j.compras.listar()["itens"] if i["nome"] == "Cachaça"][0]
        self.assertEqual(cachaca["texto"], "30 ml")
        # guardou cachaça: a receita aberta se atualiza sozinha
        self.j.pontes[0].salvar({"nome": "Cachaça", "categoria": "Bebidas", "quantidade": "1", "unidade": "L",
                                 "local": "despensa", "validade": ""})
        self.j.processar()
        self.assertEqual(self._v(d.property("disp"))["estado"], "da")
        self.j.objeto("ModalReceitas").close()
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
