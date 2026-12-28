"""Abre o app sem tela (offscreen) com um banco de teste. Usado pelo teste da interface
e pela captura de telas. Nunca mexe no banco de verdade."""
import json
import os
import sys
import tempfile
from datetime import date, timedelta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["TAVERNA_DB"] = os.path.join(tempfile.mkdtemp(prefix="taverna-teste-"), "teste.db")
sys.path.insert(0, RAIZ)

from PySide6.QtCore import QEvent, QMetaObject, QObject, QPointF, Qt, QUrl, Q_ARG  # noqa: E402
from PySide6.QtGui import QGuiApplication, QKeyEvent, QMouseEvent  # noqa: E402
from PySide6.QtQml import QQmlApplicationEngine  # noqa: E402
from PySide6.QtQuickControls2 import QQuickStyle  # noqa: E402

from taverna.banco import Banco  # noqa: E402
from taverna.estoque import Estoque  # noqa: E402
from taverna.itens import Catalogo  # noqa: E402
from taverna.alforjes import Alforjes  # noqa: E402
from taverna.compras import Compras  # noqa: E402
from taverna.compras.listas import Listas  # noqa: E402
from taverna.cozinha import Disponibilidade, Fazer  # noqa: E402
from taverna.ponte import PonteAlforjes, PonteCompras, PonteCozinha, PonteEstoque, PonteListas, PonteFormato, PonteItens, PonteReceitas  # noqa: E402
from taverna.receitas import Receitas  # noqa: E402
from taverna.receitas.importar import Importador  # noqa: E402
from taverna.remedios.consulta import Remedios  # noqa: E402

EXEMPLOS = [
    ("Leite", "Laticínios", 2, "L", "geladeira", -1),
    ("Iogurte natural", "Laticínios", 4, "un", "geladeira", 2),
    ("Queijo minas", "Laticínios", 300, "g", "geladeira", 9),
    ("Cerveja", "Bebidas", 6, "lata", "geladeira", 120),
    ("Ovos", "Outros", 0, "un", "geladeira", 20),
    ("Arroz", "Grãos e massas", 5, "kg", "despensa", 200),
    ("Biscoito", "Doces e lanches", 1, "pacote", "despensa", 1),
    ("Sal", "Temperos", 1, "kg", "despensa", None),
    ("Dipirona", "Remédios", 2, "cartela", "botica", 400),
]


class Janela:
    def __init__(self, largura=1280, altura=900, exemplos=True, rede_falsa=True):
        if rede_falsa:
            from tests import rede_falsa
            rede_falsa.instalar()
        self.app = QGuiApplication.instance() or QGuiApplication(sys.argv)
        # preferências da tela (ex: lista ou blocos) dos testes ficam separadas das do Miguel
        self.app.setApplicationName("Taverna UP (testes)")
        self.app.setOrganizationName("Taverna UP (testes)")
        from PySide6.QtCore import QStandardPaths
        QStandardPaths.setTestModeEnabled(True)
        QQuickStyle.setStyle("Basic")
        self.banco = Banco()
        self.catalogo = Catalogo(self.banco)
        self.remedios = Remedios()
        self.estoque = Estoque(self.banco, self.catalogo, self.remedios)
        if exemplos:
            for nome, cat, qtd, un, local, dias in EXEMPLOS:
                val = (date.today() + timedelta(days=dias)).isoformat() if dias is not None else None
                self.estoque.adicionar(nome, cat, qtd, un, local, val)
        self.compras = Compras(self.banco, self.catalogo)
        self.disponibilidade = Disponibilidade(self.banco)
        self.listas = Listas(self.banco, self.catalogo, self.compras)
        if exemplos:  # listas salvas: "Churrasco de sábado" aberta, com itens que já existem no livro
            churrasco = self.listas.criar("Churrasco de sábado")
            self.listas.adicionar(churrasco, "Cerveja", "12", "lata")
            self.listas.adicionar(churrasco, "Sal", "1", "kg")
            self.listas.adicionar(churrasco, "Biscoito", "2", "pacote")
        if exemplos:  # B-02: leite com mínimo de 3 L (tem 2) e uma coisa posta à mão
            self.compras.definir_minimo(self.catalogo.achar("Leite"), 3, "L")
            self.compras.definir_minimo(self.catalogo.achar("Ovos"), 6, "un")
            self.compras.adicionar("Fermento", "2", "pacote")
        self.receitas = Receitas(self.banco, self.catalogo)
        self.importador = Importador(self.receitas)
        if exemplos:
            self._receitas_exemplo()
        self.pontes = (PonteEstoque(self.estoque), PonteFormato(), PonteReceitas(self.receitas, self.importador, self.disponibilidade),
                       PonteItens(self.catalogo, self.remedios), PonteAlforjes(Alforjes(self.banco)),
                       PonteCompras(self.compras), PonteCozinha(self.disponibilidade, self.listas, Fazer(self.banco, self.disponibilidade)),
                       PonteListas(self.listas, self.estoque))
        self.pontes[3].dadosMudaram.connect(self.pontes[0].dadosMudaram)
        self.pontes[3].dadosMudaram.connect(self.pontes[2].dadosMudaram)
        self.pontes[4].dadosMudaram.connect(self.pontes[0].dadosMudaram)
        self.pontes[0].dadosMudaram.connect(self.pontes[5].dadosMudaram)
        self.pontes[3].dadosMudaram.connect(self.pontes[5].dadosMudaram)
        for origem in (self.pontes[0], self.pontes[2], self.pontes[3]):
            origem.dadosMudaram.connect(self.pontes[6].mudou)
        for origem in (self.pontes[0], self.pontes[3], self.pontes[5]):
            origem.dadosMudaram.connect(self.pontes[7].dadosMudaram)
        self.pontes[7].estoqueMudou.connect(self.pontes[0].dadosMudaram)
        self.pontes[6].comprasMudou.connect(self.pontes[7].dadosMudaram)
        self.pontes[6].estoqueMudou.connect(self.pontes[0].dadosMudaram)
        self.avisos_qml = []
        self.engine = QQmlApplicationEngine()
        self.engine.warnings.connect(lambda ws: self.avisos_qml.extend(w.toString() for w in ws))
        ctx = self.engine.rootContext()
        ctx.setContextProperty("estoque", self.pontes[0])
        ctx.setContextProperty("formato", self.pontes[1])
        ctx.setContextProperty("receitas", self.pontes[2])
        ctx.setContextProperty("itens", self.pontes[3])
        ctx.setContextProperty("alforjes", self.pontes[4])
        ctx.setContextProperty("compras", self.pontes[5])
        ctx.setContextProperty("cozinha", self.pontes[6])
        ctx.setContextProperty("listas", self.pontes[7])
        with open(os.path.join(RAIZ, "VERSION"), encoding="utf-8") as f:
            ctx.setContextProperty("versaoApp", f.read().strip())
        cena = os.path.join(RAIZ, "assets", "scene")
        with open(os.path.join(cena, "hotspots.json"), encoding="utf-8") as f:
            ctx.setContextProperty("cenarioDados", json.load(f))
        ctx.setContextProperty("pastaCenario", QUrl.fromLocalFile(cena + "/"))
        self.engine.load(QUrl.fromLocalFile(os.path.join(RAIZ, "qml", "Main.qml")))
        self.raiz = self.engine.rootObjects()[0]
        # começa sempre no padrão do app (blocos em todos os locais), não importa o que ficou guardado
        self.objeto("ModalEstoque").setProperty("visoes", {"geladeira": "blocos", "despensa": "blocos", "botica": "blocos"})
        self.raiz.setWidth(largura)
        self.raiz.setHeight(altura)
        self.processar()

    def _receitas_exemplo(self):
        from taverna import fotos
        dados = os.path.join(RAIZ, "tests", "dados")
        # botica: um remédio com foto da caixa e da cartela, e um sem data (B-20, B-22)
        self.estoque.adicionar("Dorflex", "Remédios", 1, "caixa", "botica", None)
        dorflex = self.catalogo.achar("Dorflex")
        self.catalogo.guardar_foto_arquivo(dorflex, os.path.join(dados, "foto.jpg"))
        self.catalogo.guardar_cartela_arquivo(dorflex, os.path.join(dados, "foto2.png"))
        self.estoque.guardar_etiquetas("Dorflex", "dor muscular, dor de cabeça")
        self.estoque.guardar_etiquetas("Dipirona", "dor de cabeça, febre")
        # um colírio aberto há 20 dias (B-19)
        colirio = self.estoque.adicionar("Colírio Lacrifilm", "Remédios", 1, "frasco", "botica",
                                         (date.today() + timedelta(days=300)).isoformat(), "5 MG/ML SOL OFT CT FR GOT X 15 ML")
        self.estoque.abrir(colirio, 28, (date.today() - timedelta(days=20)).isoformat())
        # um alforje de viagem com o colírio, que vence antes da volta (B-21)
        alforjes = Alforjes(self.banco)
        kit = alforjes.criar("Viagem pra SC", (date.today() + timedelta(days=3)).isoformat(),
                             (date.today() + timedelta(days=12)).isoformat())
        alforjes.colocar(kit, colirio)
        alforjes.criar("Mochila")
        with open(os.path.join(dados, "ingrediente.png"), "rb") as f:
            self.catalogo.foto_da_api(self.catalogo.resolver("Limão", "Lime"), f.read())
        f1 = fotos.guardar_arquivo(os.path.join(dados, "foto.jpg"))
        f2 = fotos.guardar_arquivo(os.path.join(dados, "foto2.png"))
        self.receitas.salvar({"id": 0, "tipo": "drink", "nome": "Caipirinha", "categoria": "Com álcool", "foto": f1,
                              "preparo": "1. Corte o limão em gomos e macere com o açúcar.\n2. Complete o copo com gelo.\n3. Adicione a cachaça e mexa.",
                              "ingredientes": [{"quantidade": "1", "unidade": "un", "nome": "Limão"},
                                               {"quantidade": "2", "unidade": "colher (sopa)", "nome": "Açúcar"},
                                               {"quantidade": "60", "unidade": "ml", "nome": "Cachaça"},
                                               {"quantidade": "", "unidade": "a gosto", "nome": "Gelo"}]})
        r = self.receitas.salvar({"id": 0, "tipo": "drink", "nome": "Limonada suíça", "categoria": "Sem álcool", "foto": f2,
                                  "preparo": "", "ingredientes": [{"quantidade": "2", "unidade": "un", "nome": "Limão"},
                                                                  {"quantidade": "500", "unidade": "ml", "nome": "Água"}]})
        self.receitas.alternar_favorita(r)
        self.receitas.salvar({"id": 0, "tipo": "drink", "nome": "Negroni", "categoria": "Com álcool", "preparo": "",
                              "ingredientes": [{"quantidade": "30", "unidade": "ml", "nome": "Gin"}]})

    # ---------- achar coisas ----------
    def objeto(self, nome_classe):
        for o in self.raiz.findChildren(QObject):
            if o.metaObject().className().startswith(nome_classe):
                return o
        raise LookupError(nome_classe)

    def por_nome(self, object_name):
        return self.raiz.findChild(QObject, object_name)

    # ---------- ações ----------
    def processar(self, vezes=3):
        for _ in range(vezes):
            self.app.processEvents()

    def abrir_estoque(self, local):
        QMetaObject.invokeMethod(self.objeto("ModalEstoque"), "abrirEm", Q_ARG("QVariant", local), Q_ARG("QVariant", 0))
        self.processar()

    def todos_itens(self, item=None):
        """Todos os itens visuais (inclusive os criados por ListView, que não aparecem em findChildren)."""
        item = item or self.raiz.contentItem()
        for filho in item.childItems():
            yield filho
            yield from self.todos_itens(filho)

    def visao(self, nome):
        """'lista' ou 'blocos' no local aberto agora"""
        QMetaObject.invokeMethod(self.objeto("ModalEstoque"), "mudarVisao", Q_ARG("QVariant", nome))
        self.esperar(0.3)  # a grade cria os cartões depois de ganhar tamanho

    def abrir_formulario(self):
        """Clica em "+ Guardar item novo" (o formulário começa recolhido) e espera o foco ir pro Nome."""
        QMetaObject.invokeMethod(self.objeto("ModalEstoque"), "abrirFormulario")
        self.processar(6)

    def abrir_receitas(self, tipo, modo="lista", receita_id=0):
        m = self.objeto("ModalReceitas")
        QMetaObject.invokeMethod(m, "abrir", Q_ARG("QVariant", tipo))
        if modo == "detalhe":
            QMetaObject.invokeMethod(m, "ver", Q_ARG("QVariant", receita_id))
        elif modo == "editor":
            QMetaObject.invokeMethod(m, "editar", Q_ARG("QVariant", receita_id))
        elif modo == "importar":
            m.setProperty("modo", "importar")
        self.processar()
        return m

    def esperar(self, segundos=0.6):
        import time
        fim = time.time() + segundos
        while time.time() < fim:
            self.processar(1)

    def esperar_ate(self, condicao, limite=5.0):
        """Processa eventos até a condição ficar verdadeira (pra coisas em segundo plano)."""
        import time
        fim = time.time() + limite
        while not condicao():
            if time.time() > fim:
                raise TimeoutError("demorou demais")
            self.processar(1)
            time.sleep(0.01)

    def abrir_quadro(self):
        self.objeto("ModalQuadro").open()
        self.processar()

    def tecla(self, key, texto="", modificador=Qt.NoModifier):
        for tipo in (QEvent.KeyPress, QEvent.KeyRelease):
            QGuiApplication.sendEvent(self.raiz, QKeyEvent(tipo, key, modificador, texto))
        self.processar(1)

    def estoque_pra_caipirinha(self):
        """Etapa 3: Caipirinha com cada estado (limão tem, açúcar confira, cachaça pouco, gelo tenho sempre)
        e Limonada suíça dando pra fazer (água tenho sempre)."""
        self.estoque.adicionar("Limão", "Frutas e verduras", 4, "un", "geladeira", None)
        self.estoque.adicionar("Açúcar", "Doces e lanches", 1, "kg", "despensa", None)
        self.estoque.adicionar("Cachaça", "Bebidas", 30, "ml", "despensa", None)
        for nome in ("Gelo", "Água"):
            self.catalogo.definir_sempre_tem(self.catalogo.achar(nome), True)
        self.pontes[0].dadosMudaram.emit()
        self.processar()

    def busca_rapida(self, texto):
        """Ctrl+K e digita (B-04)."""
        self.tecla(Qt.Key_K, "", Qt.ControlModifier)
        self.processar(4)
        self.digitar(texto)
        self.processar(3)

    def rolar_quadro_ate_o_fim(self):
        """Rola o que estiver aberto até o fim (usado pra ver a lista de compras no quadro)."""
        for o in self.todos_itens():
            if o.metaObject().className() == "QQuickFlickable" and o.property("contentHeight") > o.property("height"):
                o.setProperty("contentY", o.property("contentHeight") - o.property("height"))
        self.processar()

    def digitar(self, texto):
        for ch in texto:
            self.tecla(Qt.Key(ord(ch.upper())) if ch.isalnum() else Qt.Key_Space, ch)

    def mover_mouse(self, x, y):
        p = QPointF(x, y)
        QGuiApplication.sendEvent(self.raiz, QMouseEvent(QEvent.MouseMove, p, p, Qt.NoButton, Qt.NoButton, Qt.NoModifier))
        self.processar()

    def capturar(self, caminho):
        self.processar()
        self.raiz.grabWindow().save(caminho)
        return caminho

    def fechar(self):
        # a tela sai antes das pontes, senão o QML reclama de "null" ao fechar
        self.raiz = None
        self.engine = None
        self.processar()
        self.importador.fechar()
        self.remedios.fechar()
        self.banco.fechar()
