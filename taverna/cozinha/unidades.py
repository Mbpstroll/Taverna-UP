"""Unidade do ingrediente da receita, pronta pra comparar com o estoque."""
from ..compras.medidas import converter
from .constantes import FOLGA, UNIDADES_A_GOSTO, UNIDADES_UN


def normalizar(quantidade, unidade):
    """(quantidade, unidade) da receita -> (quantidade ou None, unidade).
    None = "a gosto": sem quantidade, quantidade 0 ou medida que não se compara (pitada, pra decorar...)."""
    un = (unidade or "").strip()
    if quantidade is None or quantidade <= FOLGA or un.lower() in UNIDADES_A_GOSTO:
        return None, "a gosto"
    if un.lower() in UNIDADES_UN:
        return float(quantidade), "un"
    if un == "l":
        un = "L"
    return float(quantidade), un


def na_unidade(quantidade, de, para):
    """Converte se der (mesma unidade, g/kg, ml/L). None se não dá."""
    return converter(quantidade, de, para)
