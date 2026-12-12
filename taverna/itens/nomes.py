"""Comparação de nomes: o que conta como "o mesmo item"."""
from ..util.texto import sem_acento

MEDIDAS = {"g": "peso", "kg": "peso", "ml": "volume", "L": "volume", "l": "volume"}


def limpar(nome):
    """Tira espaços sobrando. 'leite  integral ' -> 'leite integral'."""
    return " ".join((nome or "").split())


def chave(nome):
    """'Limão ' -> 'limao'"""
    return sem_acento(limpar(nome))


def variacoes(nome):
    """Chaves que contam como o mesmo item: a exata primeiro, depois singular/plural.
    morango/morangos, açúcar/açúcares, limão/limões/limães, pão/pães, folha/folhas, item/itens."""
    c = chave(nome)
    if not c:
        return []
    v = [c, c + "s", c + "es"]
    if c.endswith(("oes", "aes")):
        v.append(c[:-3] + "ao")
    if c.endswith("ao"):
        v += [c[:-2] + "oes", c[:-2] + "aes"]
    if c.endswith("ns"):
        v.append(c[:-2] + "m")
    if c.endswith("m"):
        v.append(c[:-1] + "ns")
    if c.endswith("es"):
        v.append(c[:-2])
    if c.endswith("s"):
        v.append(c[:-1])
    return list(dict.fromkeys(v))


def tipo_medida(unidade):
    """Peso, volume ou unidade, pela unidade usada. Guardado pra Etapa 3."""
    if not unidade:
        return None
    return MEDIDAS.get(unidade, "unidade")
