"""Exposto pra tela como `listas` (listas de compras salvas, na cesta do mercador)."""
from PySide6.QtCore import QObject, QUrl, Signal, Slot


def _url(caminho):
    return QUrl.fromLocalFile(caminho).toString() if caminho else ""


def _com_urls(itens):
    return [dict(i, foto=_url(i.get("foto"))) for i in itens]


class PonteListas(QObject):
    dadosMudaram = Signal()
    # estoqueMudou: o Comprei ou o desfazer mexeu no estoque (ligado ao estoque.dadosMudaram, num sentido só)
    estoqueMudou = Signal()
    erro = Signal(str)

    def __init__(self, listas, estoque, parent=None):
        super().__init__(parent)
        self.listas = listas
        self.estoque = estoque

    def _tentar(self, funcao, *args, estoque=False):
        try:
            r = funcao(*args)
        except ValueError as e:
            self.erro.emit(str(e))
            return None
        if estoque:
            self.estoqueMudou.emit()
        self.dadosMudaram.emit()
        return r

    @Slot(result="QVariant")
    def abertas(self):
        return self.listas.abertas()

    @Slot(result="QVariant")
    def historico(self):
        return self.listas.historico()

    @Slot(int, result="QVariant")
    def itens(self, lista_id):
        try:
            d = self.listas.itens(lista_id)
        except ValueError:
            return {}
        d["pendentes"] = _com_urls(d["pendentes"])
        d["comprados"] = _com_urls(d["comprados"])
        return d

    @Slot(result="QVariant")
    def estadoCenario(self):
        """A cesta pulsa quando a "Faltando em casa" tem item."""
        fixa = self.listas.abertas()[0]
        return {"cesta": {"status": "vencendo" if fixa["pendentes"] else "ok", "contagem": fixa["pendentes"]}}

    @Slot(str, result=str)
    def nomeLivre(self, nome):
        return self.listas.nome_livre(nome)

    @Slot(str, result=int)
    def criar(self, nome):
        return self._tentar(self.listas.criar, nome) or 0

    @Slot(int, str, result=bool)
    def renomear(self, lista_id, nome):
        return self._tentar(self.listas.renomear, lista_id, nome) is not None or False

    @Slot(int, result=bool)
    def apagar(self, lista_id):
        try:
            self.listas.apagar(lista_id)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self.dadosMudaram.emit()
        return True

    @Slot(int, str, str, str, result=bool)
    def adicionar(self, lista_id, nome, quantidade, unidade):
        return bool(self._tentar(self.listas.adicionar, lista_id, nome, quantidade, unidade))

    @Slot(int, result=str)
    def retirar(self, linha_id):
        """'concluida', 'apagada', '' (ou 'erro')."""
        r = self._tentar(self.listas.retirar, linha_id)
        return "erro" if r is None else r

    @Slot(int, result=str)
    def comprei(self, linha_id):
        r = self._tentar(self.listas.comprei, linha_id, self.estoque, estoque=True)
        return "erro" if r is None else r

    @Slot(int)
    def compreiAutomatico(self, item_id):
        self._tentar(self.listas.comprei_automatico, item_id, self.estoque, estoque=True)

    @Slot(int, result=str)
    def desfazer(self, linha_id):
        """Mensagem pra tela."""
        r = self._tentar(self.listas.desfazer, linha_id, estoque=True)
        if r is None:
            return ""
        return "Voltou pra lista e saiu do estoque." if r["estoque"] else \
            "Voltou pra lista. O estoque não foi mexido (você já tinha mexido nesse item)."

    @Slot(int, result=int)
    def usarDeNovo(self, lista_id):
        return self._tentar(self.listas.usar_de_novo, lista_id) or 0

    @Slot(int, int, float, str, result=bool)
    def mandarPraLista(self, destino_id, item_id, quantidade, unidade):
        return self._tentar(self.listas.mandar_pra_lista, destino_id, item_id, quantidade or None, unidade) is not None

    @Slot(result=int)
    def ultimaEscolhida(self):
        return self.listas.ultima_escolhida()
