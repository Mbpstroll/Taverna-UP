"""Números e quantidades no jeito brasileiro."""
from .constantes import PLURAIS


def numero(valor):
    """2.0 -> '2', 2.5 -> '2,5', 0.955 -> '0,955' (3 casas: 1 ml de um item em L não some)"""
    if abs(valor - round(valor)) < 1e-9:
        return str(int(round(valor)))
    return f"{valor:.3f}".rstrip("0").rstrip(".").replace(".", ",")


def unidade(valor, unidade):
    """(6, 'lata') -> 'latas'; (1, 'lata') -> 'lata'"""
    return PLURAIS.get(unidade, unidade) if abs(valor - 1) > 1e-9 else unidade


def quantidade(valor, un):
    """(6, 'lata') -> '6 latas'"""
    return f"{numero(valor)} {unidade(valor, un)}"


def ler_numero(valor):
    """Aceita 2, '2', '2,5'. Retorna float ou None."""
    if isinstance(valor, (int, float)):
        return float(valor)
    try:
        return float(str(valor).replace(",", ".").strip())
    except ValueError:
        return None
