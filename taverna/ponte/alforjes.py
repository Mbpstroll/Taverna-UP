"""Exposto pra tela como `alforjes` (B-21)."""
from PySide6.QtCore import QObject, Signal, Slot

from ..estoque.formatar import ler_numero


class PonteAlforjes(QObject):
    dadosMudaram = Signal()
    erro = Signal(str)

    def __init__(self, alforjes, parent=None):
        super().__init__(parent)
        self.alforjes = alforjes

    def _tentar(self, funcao, *args):
        """(deu certo, resultado)"""
        try:
            resultado = funcao(*args)
        except ValueError as e:
            self.erro.emit(str(e))
            return False, None
        self.dadosMudaram.emit()
        return True, resultado

    def _quantidade(self, texto):
        """'' = tudo; texto que não é número vira erro (nunca 'tudo' sem querer)."""
        if not texto:
            return True, None
        qtd = ler_numero(texto)
        if qtd is None:
            self.erro.emit("Quantidade inválida.")
            return False, None
        return True, qtd

    # ---------- leitura ----------
    @Slot(result="QVariant")
    def listar(self):
        return self.alforjes.listar()

    @Slot(int, result="QVariant")
    def obter(self, kit_id):
        try:
            return self.alforjes.obter(kit_id)
        except ValueError:
            return {}

    @Slot(result="QVariant")
    def disponiveis(self):
        return self.alforjes.disponiveis()

    @Slot(result="QVariant")
    def pendencias(self):
        return self.alforjes.pendencias()

    # ---------- escrita ----------
    @Slot(str, str, str, result=int)
    def criar(self, nome, ida, volta):
        ok, kit_id = self._tentar(self.alforjes.criar, nome, ida or None, volta or None)
        return kit_id if ok else 0

    @Slot(int, str, str, str, result=bool)
    def editar(self, kit_id, nome, ida, volta):
        return self._tentar(self.alforjes.editar, kit_id, nome, ida or None, volta or None)[0]

    @Slot(int, int, str, result=bool)
    def colocar(self, kit_id, entrada_id, quantidade):
        """quantidade vazia = tudo"""
        ok, qtd = self._quantidade(quantidade)
        return ok and self._tentar(self.alforjes.colocar, kit_id, entrada_id, qtd)[0]

    @Slot(int, str)
    def devolver(self, kit_item_id, quantidade):
        ok, qtd = self._quantidade(quantidade)
        if ok:
            self._tentar(self.alforjes.devolver, kit_item_id, qtd)

    @Slot(int)
    def usar(self, kit_item_id):
        self._tentar(self.alforjes.usar, kit_item_id, 1)

    @Slot(int)
    def desmontar(self, kit_id):
        self._tentar(self.alforjes.desmontar, kit_id)
