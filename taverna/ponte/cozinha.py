"""Exposto pra tela como `cozinha` (Etapa 3: estoque x receitas)."""
from PySide6.QtCore import QObject, Signal, Slot


class PonteCozinha(QObject):
    # mudou: o "dá pra fazer" pode ter mudado (estoque, receitas ou livro mudaram). Só recebe, nunca devolve
    mudou = Signal()
    # comprasMudou: "Pôr o que falta na lista" mexeu numa lista (ligado ao listas.dadosMudaram, num sentido só)
    comprasMudou = Signal()
    # estoqueMudou: o "Fiz essa receita" tirou do estoque (ligado ao estoque.dadosMudaram, num sentido só)
    estoqueMudou = Signal()
    erro = Signal(str)

    def __init__(self, disponibilidade, listas, fazer, parent=None):
        super().__init__(parent)
        self.disponibilidade = disponibilidade
        self.fazer = fazer
        self.listas = listas

    @Slot(int, result="QVariant")
    def detalhe(self, receita_id):
        return self.disponibilidade.detalhe(receita_id)

    @Slot(int, int, result=int)
    def porNaLista(self, receita_id, lista_id):
        """Quantos itens entraram na lista escolhida (o que já estava é pulado). Lembra a escolha. -1 = erro."""
        try:
            entraram = self.listas.adicionar_itens(lista_id, self.disponibilidade.que_faltam(receita_id))
        except ValueError as e:
            self.erro.emit(str(e))
            return -1
        self.listas.lembrar_escolhida(lista_id)
        self.comprasMudou.emit()
        return entraram

    @Slot(int, result="QVariant")
    def planoFiz(self, receita_id):
        return self.fazer.plano(receita_id)

    @Slot("QVariant", result=int)
    def confirmarFiz(self, saidas):
        """Tira do estoque o que está nos campos. Retorna quantos itens saíram, -1 = erro (nada foi tirado)."""
        try:
            n = self.fazer.aplicar(saidas.toVariant() if hasattr(saidas, "toVariant") else saidas)
        except ValueError as e:
            self.erro.emit(str(e))
            return -1
        self.estoqueMudou.emit()
        return n
