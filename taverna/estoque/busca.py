"""Busca rápida (B-04, Ctrl+K): acha um item em qualquer local do estoque."""
from ..util.texto import sem_acento

LIMITE = 12


def peso(item, termo):
    """0 = nome começa com o termo, 1 = alguma palavra do nome começa, 2 = nome contém,
    3 = princípio ativo ou categoria contém. None = não bate."""
    nome = sem_acento(item["nome"])
    if nome.startswith(termo):
        return 0
    if any(p.startswith(termo) for p in nome.split()):
        return 1
    if termo in nome:
        return 2
    if termo in sem_acento(item.get("principio") or "") or termo in sem_acento(item.get("categoria") or ""):
        return 3
    return None


def buscar(itens, texto, limite=LIMITE):
    """itens: as entradas do estoque (todas os locais). Melhores primeiro; empate: vence antes, depois nome."""
    termo = sem_acento(" ".join((texto or "").split()))
    if not termo:
        return []
    achados = []
    for item in itens:
        p = peso(item, termo)
        if p is not None:
            achados.append((p, item))
    # itens() já vem na ordem de validade; sorted é estável, então o empate mantém essa ordem
    achados.sort(key=lambda t: t[0])
    return [item for _, item in achados[:limite]]
