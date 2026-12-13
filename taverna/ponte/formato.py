"""Exposto pra tela como `formato`: datas, prazos e quantidades em texto."""
from PySide6.QtCore import QObject, Slot

from ..estoque import formatar, validade


class PonteFormato(QObject):
    @Slot(str, result=str)
    def prazo(self, iso):
        return validade.prazo_de(iso)

    @Slot(str, result=str)
    def atalhoValidade(self, atalho):
        return validade.somar_validade(atalho)

    @Slot(str, result=str)
    def lerData(self, texto):
        return validade.ler_data(texto)

    @Slot(str, result=str)
    def dataCurta(self, iso):
        return validade.data_curta(iso)

    @Slot(str, result=str)
    def dataBonita(self, iso):
        return validade.data_bonita(iso)

    @Slot(float, result=str)
    def numero(self, valor):
        return formatar.numero(valor)

    @Slot(float, str, result=str)
    def unidade(self, valor, unidade):
        return formatar.unidade(valor, unidade)

    @Slot(float, str, result=str)
    def quantidade(self, valor, unidade):
        return formatar.quantidade(valor, unidade)
