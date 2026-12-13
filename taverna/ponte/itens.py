"""Exposto pra tela como `itens` (livro de registros + autocompletar compartilhado)."""
from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot

from ..estoque.constantes import CATEGORIAS, LOCAIS, UNIDADES
from ..itens.edicao import TIPOS_MEDIDA
from ..remedios.consulta import juntar_sugestoes


def _url(caminho):
    return QUrl.fromLocalFile(caminho).toString() if caminho else ""


class PonteItens(QObject):
    dadosMudaram = Signal()
    erro = Signal(str)

    def __init__(self, catalogo, remedios=None, parent=None):
        super().__init__(parent)
        self.catalogo = catalogo
        self.remedios = remedios

    def _feito(self):
        self.dadosMudaram.emit()
        return True

    def _tentar(self, funcao, *args):
        try:
            funcao(*args)
        except (ValueError, OSError) as e:
            self.erro.emit(str(e) if isinstance(e, ValueError) else "Não consegui abrir essa foto.")
            return False
        return self._feito()

    # ---------- constantes ----------
    @Property("QVariant", constant=True)
    def tiposMedida(self):
        return list(TIPOS_MEDIDA)

    @Property("QVariant", constant=True)
    def todasCategorias(self):
        vistas = []
        for lista in CATEGORIAS.values():
            vistas += [c for c in lista if c not in vistas]
        return vistas

    @Property("QVariant", constant=True)
    def unidades(self):
        return UNIDADES

    @Property("QVariant", constant=True)
    def locais(self):
        return LOCAIS

    # ---------- leitura ----------
    @Slot(str, str, result="QVariant")
    def sugestoes(self, texto, local):
        proprias = self.catalogo.sugestoes(texto, local or None)
        if local == "botica" and self.remedios is not None:
            return juntar_sugestoes(proprias, self.remedios.buscar(texto))
        return [dict(s, doCatalogo=False) for s in proprias]

    @Slot(str, result="QVariant")
    def apresentacoes(self, nome):
        """Apresentações do remédio no catálogo (500 mg, gotas...). Vazio se não for do catálogo."""
        return self.remedios.apresentacoes(nome) if self.remedios is not None else []

    @Slot(str, result=str)
    def fotoDoNome(self, nome):
        """URL da foto do item com esse nome ('' se não existe ou não tem foto). Usado nos blocos do editor de receita."""
        item_id = self.catalogo.achar(nome) if nome.strip() else None
        return _url(self.catalogo.foto(item_id)) if item_id else ""

    @Slot(str, result=bool)
    def itemNovo(self, nome):
        """True se o nome ainda não existe na lista (mostra a etiqueta "item novo")."""
        return bool(nome.strip()) and not self.catalogo.existe(nome)

    @Slot(str, str, str, result="QVariant")
    def listar(self, filtro, busca, local):
        r = self.catalogo.listar(filtro or "todos", busca or "", local or "")
        r["itens"] = [dict(i, foto=_url(i["foto"])) for i in r["itens"]]
        return r

    @Slot(int, result="QVariant")
    def obter(self, item_id):
        r = self.catalogo.obter(item_id)
        if not r:
            return {}
        r["foto"] = _url(r["foto"])
        r["fotoCartela"] = _url(r.get("fotoCartela"))
        return r

    # ---------- edição ----------
    @Slot(int, str, result="QVariant")
    def renomear(self, item_id, novo):
        try:
            r = self.catalogo.renomear(item_id, novo)
        except ValueError as e:
            self.erro.emit(str(e))
            return {"ok": False}
        if r["ok"]:
            self._feito()
        return r

    @Slot(int, int, int, int, result=bool)
    def juntar(self, fica_id, sai_id, nome_de_id, foto_de_id):
        return self._tentar(self.catalogo.juntar, fica_id, sai_id, nome_de_id, foto_de_id)

    @Slot(int, result=bool)
    def apagar(self, item_id):
        return self._tentar(self.catalogo.apagar, item_id)

    @Slot(int, str, result=bool)
    def trocarFoto(self, item_id, url_arquivo):
        return self._tentar(self.catalogo.guardar_foto_arquivo, item_id, QUrl(url_arquivo).toLocalFile())

    @Slot(int, result=bool)
    def tirarFoto(self, item_id):
        return self._tentar(self.catalogo.definir_foto, item_id, "")

    @Slot(int, str, result=bool)
    def salvarEtiquetas(self, item_id, texto):
        return self._tentar(self.catalogo.definir_etiquetas, item_id, texto)

    @Slot(int, str, result=bool)
    def trocarCartela(self, item_id, url_arquivo):
        return self._tentar(self.catalogo.guardar_cartela_arquivo, item_id, QUrl(url_arquivo).toLocalFile())

    @Slot(int, result=bool)
    def tirarCartela(self, item_id):
        return self._tentar(self.catalogo.definir_cartela, item_id, "")

    @Slot(int, str, str, str, str, result=bool)
    def salvarPadroes(self, item_id, categoria, local, unidade, tipo_medida):
        return self._tentar(self.catalogo.salvar_padroes, item_id, categoria, local, unidade, tipo_medida)

    # ---------- Etapa 3: pode usar no lugar e tenho sempre ----------
    @Slot(int, str, result=bool)
    def ligar(self, item_id, nome):
        return self._tentar(self.catalogo.ligar, item_id, nome)

    @Slot(int, int, result=bool)
    def desligar(self, item_id, usa_id):
        return self._tentar(self.catalogo.desligar, item_id, usa_id)

    @Slot(int, bool, result=bool)
    def definirSempreTem(self, item_id, ligado):
        return self._tentar(self.catalogo.definir_sempre_tem, item_id, ligado)

    @Slot(int, str, result=bool)
    def removerNome(self, item_id, chave):
        return self._tentar(self.catalogo.remover_nome, item_id, chave)
