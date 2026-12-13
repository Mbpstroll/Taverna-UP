"""Exposto pra tela como `estoque`."""
from datetime import date

from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from ..estoque import constantes
from ..estoque.formatar import ler_numero


def _url(caminho):
    return QUrl.fromLocalFile(caminho).toString() if caminho else ""


def _com_urls(item):
    return dict(item, foto=_url(item.get("foto")), fotoCartela=_url(item.get("fotoCartela")))


class PonteEstoque(QObject):
    dadosMudaram = Signal()
    erro = Signal(str)

    def __init__(self, estoque, parent=None):
        super().__init__(parent)
        self.estoque = estoque

    # ---------- constantes ----------
    @Property("QVariant", constant=True)
    def locais(self):
        return constantes.LOCAIS

    @Property("QVariant", constant=True)
    def unidades(self):
        return constantes.UNIDADES

    @Property(int, constant=True)
    def diasVencendo(self):
        return constantes.DIAS_VENCENDO

    @Slot(str, result="QVariant")
    def categorias(self, local):
        return constantes.CATEGORIAS.get(local, ["Outros"])

    # ---------- leitura ----------
    @Slot(str, str, str, result="QVariant")
    def listar(self, local, filtro, busca):
        r = self.estoque.listar(local, filtro or "todos", busca or "")
        r["itens"] = [_com_urls(i) for i in r["itens"]]
        return r

    @Slot(result="QVariant")
    def estadosCenario(self):
        return self.estoque.estados_cenario()

    @Slot(result="QVariant")
    def alertas(self):
        vencidos, vencendo = self.estoque.alertas()
        return {"vencidos": vencidos, "vencendo": vencendo, "conferir": self.estoque.pra_conferir()}

    @Slot(str, str, result="QVariant")
    def sugestoes(self, texto, local):
        return self.estoque.catalogo.sugestoes(texto, local or None)

    # ---------- escrita ----------
    @Slot("QVariant", result=bool)
    def salvar(self, dados):
        try:
            d = dict(dados.toVariant()) if hasattr(dados, "toVariant") else dict(dados)
            validade = d.get("validade") or ""
            if validade:
                date.fromisoformat(validade)
            args = (d.get("nome", ""), d.get("categoria", "Outros"), ler_numero(d.get("quantidade", 1)),
                    d.get("unidade", "un"), d.get("local", ""), validade or None, d.get("apresentacao") or None)
            item_id = int(d.get("id") or 0)
            if item_id:
                self.estoque.editar(item_id, *args)
            else:
                self.estoque.adicionar(*args)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self.dadosMudaram.emit()
        return True

    @Slot(int, float)
    def mudarQuantidade(self, item_id, delta):
        self.estoque.mudar_quantidade(item_id, delta)
        self.dadosMudaram.emit()

    @Slot(int)
    def remover(self, item_id):
        self.estoque.remover(item_id)
        self.dadosMudaram.emit()
