"""Exposto pra tela como `cozinha` (Etapa 3: estoque x receitas)."""
from PySide6.QtCore import QObject, Signal, Slot


class PonteCozinha(QObject):
    # mudou: o "dá pra fazer" pode ter mudado (estoque, receitas ou livro mudaram). Só recebe, nunca devolve
    mudou = Signal()
    # comprasMudou: "Pôr o que falta na lista" mexeu na lista (ligado ao compras.dadosMudaram, num sentido só)
    comprasMudou = Signal()
    erro = Signal(str)

    def __init__(self, disponibilidade, compras, parent=None):
        super().__init__(parent)
        self.disponibilidade = disponibilidade
        self.compras = compras

    @Slot(int, result="QVariant")
    def detalhe(self, receita_id):
        return self.disponibilidade.detalhe(receita_id)

    @Slot(int, result=int)
    def porNaLista(self, receita_id):
        """Quantos itens entraram na lista de compras (o que já estava é pulado)."""
        entraram = self.compras.adicionar_itens(self.disponibilidade.que_faltam(receita_id))
        if entraram:
            self.comprasMudou.emit()
        return entraram
