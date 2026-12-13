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

    @Property("QVariant", constant=True)
    def locaisAbrir(self):
        return list(constantes.LOCAIS_ABRIR)

    @Slot(str, result="QVariant")
    def categorias(self, local):
        return constantes.CATEGORIAS.get(local, ["Outros"])

    # ---------- leitura ----------
    @Slot(str, str, str, str, result="QVariant")
    def listar(self, local, filtro, busca, sintoma):
        r = self.estoque.listar(local, filtro or "todos", busca or "", sintoma or "")
        r["itens"] = [_com_urls(i) for i in r["itens"]]
        return r

    @Slot(str, result="QVariant")
    def buscaRapida(self, texto):
        return [_com_urls(i) for i in self.estoque.busca_rapida(texto or "")]

    @Slot(result="QVariant")
    def estadosCenario(self):
        return self.estoque.estados_cenario()

    @Slot(result="QVariant")
    def alertas(self):
        vencidos, vencendo = self.estoque.alertas()
        return {"vencidos": vencidos, "vencendo": vencendo, "conferir": self.estoque.pra_conferir()}

    @Slot(result="QVariant")
    def relatorioBoticario(self):
        r = self.estoque.relatorio_boticario()
        r["vencem"] = [_com_urls(i) for i in r["vencem"]]
        r["parados"] = [_com_urls(i) for i in r["parados"]]
        return r

    @Slot()
    def marcarRelatorioVisto(self):
        self.estoque.marcar_relatorio_visto()
        self.dadosMudaram.emit()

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
                    d.get("unidade", "un"), d.get("local", ""), validade or None, d.get("apresentacao") or None,
                    bool(d.get("semValidade")))
            item_id = int(d.get("id") or 0)
            if item_id:
                self.estoque.editar(item_id, *args)
            else:
                self.estoque.adicionar(*args)
            if d.get("etiquetas") is not None:
                self.estoque.guardar_etiquetas(d.get("nome", ""), d.get("etiquetas"))
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self.dadosMudaram.emit()
        return True

    @Slot(str, result="QVariant")
    def etiquetasUsadas(self, texto):
        return self.estoque.catalogo.etiquetas_usadas(texto or "")

    @Slot(str, result=str)
    def etiquetasDe(self, nome):
        item_id = self.estoque.catalogo.achar(nome or "")
        return ", ".join(self.estoque.catalogo.etiquetas(item_id)) if item_id else ""

    # ---------- aberto ----------
    @Slot(int, result="QVariant")
    def sugestaoAbertura(self, item_id):
        try:
            return self.estoque.sugestao_abertura(item_id)
        except ValueError:
            return {"dias": None, "tipo": "", "origem": ""}

    @Slot(int, str, str, result=bool)
    def abrir(self, item_id, dias, aberto_em):
        """aberto_em vazio = hoje; já aberto manda a data de antes pra só trocar o prazo."""
        try:
            self.estoque.abrir(item_id, dias, aberto_em or None)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self.dadosMudaram.emit()
        return True

    @Slot(int)
    def desfazerAbertura(self, item_id):
        try:
            self.estoque.desfazer_abertura(item_id)
        except ValueError as e:
            self.erro.emit(str(e))
            return
        self.dadosMudaram.emit()

    @Slot(int, float)
    def mudarQuantidade(self, item_id, delta):
        self.estoque.mudar_quantidade(item_id, delta)
        self.dadosMudaram.emit()

    @Slot(int)
    def marcarSemValidade(self, entrada_id):
        try:
            self.estoque.marcar_sem_validade(entrada_id)
        except ValueError as e:
            self.erro.emit(str(e))
            return
        self.dadosMudaram.emit()

    @Slot(int, float, str, str, result=bool)
    def comprei(self, item_id, quantidade, unidade, local):
        try:
            self.estoque.comprei(item_id, quantidade, unidade, local)
        except ValueError as e:
            self.erro.emit(str(e))
            return False
        self.dadosMudaram.emit()
        return True

    @Slot(int)
    def remover(self, item_id):
        self.estoque.remover(item_id)
        self.dadosMudaram.emit()
