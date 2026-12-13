"""Exposto pra tela como `compras` (lista de compras e "sempre ter em casa", B-02)."""
from PySide6.QtCore import QObject, QUrl, Signal, Slot


def _url(caminho):
    return QUrl.fromLocalFile(caminho).toString() if caminho else ""


class PonteCompras(QObject):
    dadosMudaram = Signal()
    erro = Signal(str)

    def __init__(self, compras, parent=None):
        super().__init__(parent)
        self.compras = compras

    def _tentar(self, funcao, *args):
        try:
            funcao(*args)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self.dadosMudaram.emit()
        return True

    @Slot(result="QVariant")
    def listar(self):
        r = self.compras.listar()
        r["itens"] = [dict(i, foto=_url(i["foto"])) for i in r["itens"]]
        return r

    @Slot(int, result="QVariant")
    def situacao(self, item_id):
        return self.compras.situacao(item_id)

    @Slot(int, str, str, result=bool)
    def definirMinimo(self, item_id, quantidade, unidade):
        return self._tentar(self.compras.definir_minimo, item_id, quantidade, unidade)

    @Slot(str, str, str, result=bool)
    def adicionar(self, nome, quantidade, unidade):
        return self._tentar(self.compras.adicionar, nome, quantidade, unidade)

    @Slot(int)
    def retirar(self, item_id):
        self._tentar(self.compras.retirar, item_id)
