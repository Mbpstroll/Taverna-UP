"""Somar o que tem em casa na unidade do mínimo (B-02).
Só converte o que dá pra converter de verdade: g e kg, ml e L. Unidades diferentes (un x caixa) não se somam."""

FATORES = {"g": ("peso", 1), "kg": ("peso", 1000), "ml": ("volume", 1), "L": ("volume", 1000), "l": ("volume", 1000)}


def converter(valor, de, para):
    """(1, 'L', 'ml') -> 1000. None se não dá pra converter (ex: 'un' pra 'caixa')."""
    if de == para:
        return valor
    a, b = FATORES.get(de), FATORES.get(para)
    if not a or not b or a[0] != b[0]:
        return None
    return valor * a[1] / b[1]


def somar(entradas, unidade):
    """entradas: [(quantidade, unidade)]. Soma tudo que converte pra `unidade`; o resto fica de fora."""
    total = 0.0
    for qtd, un in entradas:
        v = converter(qtd or 0, un, unidade)
        if v is not None:
            total += v
    return total
