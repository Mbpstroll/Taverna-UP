"""Exposto pra tela como `receitas`. A busca e o download rodam em segundo plano
pra janela não travar; o banco é sempre usado na thread principal."""
import threading

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from .. import fotos
from ..receitas import constantes
from ..receitas.importadores.rede import ErroRede


def _url(caminho):
    return QUrl.fromLocalFile(caminho).toString() if caminho else ""


def _com_urls(d):
    """Troca caminhos de foto por URLs que a tela entende (inclusive dos ingredientes)."""
    d = dict(d)
    for chave in ("foto", "previa"):
        if chave in d:
            d[chave] = _url(d[chave])
    if "ingredientes" in d:
        d["ingredientes"] = [dict(i, foto=_url(i.get("foto", ""))) if "foto" in i else i for i in d["ingredientes"]]
    return d


class PonteReceitas(QObject):
    dadosMudaram = Signal()
    erro = Signal(str)
    buscaTerminada = Signal("QVariant")
    buscaFalhou = Signal(str)
    importada = Signal(int)
    ocupadoMudou = Signal()

    # sinais internos: levam o resultado da thread de rede de volta pra principal
    _redeBuscou = Signal(int, object, str)
    _redeBaixou = Signal(int, str, object, object, object)

    def __init__(self, receitas, importador, disponibilidade=None, parent=None):
        super().__init__(parent)
        self.receitas = receitas
        self.disponibilidade = disponibilidade  # Etapa 3: "dá pra fazer" na lista
        self.importador = importador
        self._ocupado = False
        self._pedido = 0          # ignora respostas de buscas antigas
        self._ultimos = []        # resultados crus da última busca
        self._redeBuscou.connect(self._aoBuscar)
        self._redeBaixou.connect(self._aoBaixar)

    # ---------- constantes ----------
    @Property("QVariant", constant=True)
    def tipos(self):
        return constantes.TIPOS

    @Property("QVariant", constant=True)
    def unidades(self):
        return constantes.UNIDADES

    @Property(int, constant=True)
    def maxCategorias(self):
        from ..receitas.categorias import MAX_POR_RECEITA
        return MAX_POR_RECEITA

    # ---------- categorias (B-27) ----------
    @Slot(str, result="QVariant")
    def categorias(self, tipo):
        """[{id, nome, padrao, receitas}]"""
        return self.receitas.categorias.listar(tipo)

    def _categoria(self, acao, *args):
        try:
            resultado = acao(*args)
        except ValueError as e:
            self.erro.emit(str(e))
            return None
        self.dadosMudaram.emit()
        return resultado

    @Slot(str, str, result=int)
    def criarCategoria(self, tipo, nome):
        return self._categoria(self.receitas.categorias.criar, tipo, nome) or 0

    @Slot(int, str, result=bool)
    def renomearCategoria(self, categoria_id, nome):
        return self._categoria(lambda: self.receitas.categorias.renomear(categoria_id, nome) or True) is not None

    @Slot(int, int, result=bool)
    def apagarCategoria(self, categoria_id, destino_id):
        return self._categoria(lambda: self.receitas.categorias.apagar(categoria_id, destino_id) or True) is not None

    @Property(bool, notify=ocupadoMudou)
    def ocupado(self):
        return self._ocupado

    def _ocupar(self, valor):
        self._ocupado = valor
        self.ocupadoMudou.emit()

    # ---------- leitura ----------
    @Slot(str, int, str, bool, bool, result="QVariant")
    def listar(self, tipo, categoria, busca, soFavoritas, soDaPraFazer):
        estados = self.disponibilidade.estados(tipo) if self.disponibilidade else None
        r = self.receitas.listar(tipo, categoria, busca, soFavoritas, estados, soDaPraFazer)
        r["itens"] = [_com_urls(i) for i in r["itens"]]
        return r

    @Slot(int, result="QVariant")
    def obter(self, receita_id):
        r = self.receitas.obter(receita_id)
        return _com_urls(r) if r else {}

    # ---------- escrita ----------
    @Slot("QVariant", result=int)
    def salvar(self, dados):
        d = dict(dados.toVariant()) if hasattr(dados, "toVariant") else dict(dados)
        d["ingredientes"] = [dict(i) for i in (d.get("ingredientes") or [])]
        d["categorias"] = [int(i) for i in (d.get("categorias") or [])]
        try:
            receita_id = self.receitas.salvar(d)
        except ValueError as e:
            self.erro.emit(str(e))
            return 0
        self.dadosMudaram.emit()
        return receita_id

    @Slot(int)
    def alternarFavorita(self, receita_id):
        self.receitas.alternar_favorita(receita_id)
        self.dadosMudaram.emit()

    @Slot(int)
    def remover(self, receita_id):
        self.receitas.remover(receita_id)
        self.dadosMudaram.emit()

    # ---------- fotos ----------
    @Slot(str, result=str)
    def guardarFoto(self, url_arquivo):
        """Copia uma foto escolhida no computador. Retorna o nome guardado ('' se recusada)."""
        try:
            return fotos.guardar_arquivo(QUrl(url_arquivo).toLocalFile())
        except (ValueError, OSError) as e:
            self.erro.emit(str(e) if isinstance(e, ValueError) else "Não consegui abrir essa foto.")
            return ""

    @Slot(str, result=str)
    def urlFoto(self, nome):
        return _url(fotos.caminho(nome))

    @Slot(str)
    def descartarFoto(self, nome):
        """Apaga uma foto escolhida no editor que acabou não sendo salva."""
        fotos.apagar(nome)

    @Slot(int, result=str)
    def nomeFoto(self, receita_id):
        r = self.receitas.con.execute("SELECT foto FROM receitas WHERE id=?", (receita_id,)).fetchone()
        return (r["foto"] or "") if r else ""

    # ---------- importação ----------
    @Slot(str, str)
    def buscarOnline(self, tipo, termo):
        if tipo not in constantes.TIPOS or not termo.strip():
            return
        self._pedido += 1
        pedido = self._pedido
        self._ocupar(True)

        def trabalho():
            try:
                self._redeBuscou.emit(pedido, self.importador.buscar_rede(tipo, termo), "")
            except ErroRede as e:
                self._redeBuscou.emit(pedido, [], str(e))

        threading.Thread(target=trabalho, daemon=True).start()

    @Slot(int, object, str)
    def _aoBuscar(self, pedido, resultados, erro):
        if pedido != self._pedido:
            return
        self._ocupar(False)
        if erro:
            self.buscaFalhou.emit(erro)
            return
        self._ultimos = self.importador.marcar_importadas(resultados)
        self.buscaTerminada.emit([_com_urls(r) for r in self._ultimos])

    @Slot(str, int)
    def importar(self, tipo, indice):
        if self._ocupado or not (0 <= indice < len(self._ultimos)):
            return
        previa = self._ultimos[indice]
        faltando = self.importador.ingredientes_sem_foto(previa)  # consulta o banco aqui, na principal
        self._ocupar(True)

        def trabalho():
            foto = self.importador.baixar_foto(previa)
            fotos_ing = self.importador.baixar_fotos_ingredientes(faltando)
            self._redeBaixou.emit(indice, tipo, previa, foto, fotos_ing)

        threading.Thread(target=trabalho, daemon=True).start()

    @Slot(int, str, object, object, object)
    def _aoBaixar(self, indice, tipo, previa, foto_bytes, fotos_ing):
        self._ocupar(False)
        try:
            receita_id = self.importador.salvar_importada(tipo, previa, foto_bytes, fotos_ing)
        except ValueError as e:
            self.erro.emit(str(e))
            return
        previa["jaImportada"] = receita_id
        self.dadosMudaram.emit()
        self.importada.emit(receita_id)
        self.buscaTerminada.emit([_com_urls(r) for r in self._ultimos])
