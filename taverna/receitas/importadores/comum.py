"""Transforma o item cru da API na prévia usada pelo app.
Só aproveita nome, foto e ingredientes. O modo de preparo é ignorado."""
from .. import medidas
from ..traducao import traduzir

MAX_RESULTADOS = 12


def _texto(valor, limite=120):
    """Texto puro, sem quebras, com tamanho limitado."""
    return " ".join(str(valor or "").split())[:limite]


def ingredientes(item, tipo, maximo, url_foto_ingrediente):
    lista = []
    for n in range(1, maximo + 1):
        nome = _texto(item.get(f"strIngredient{n}"))
        if not nome:
            continue
        medida = _texto(item.get(f"strMeasure{n}"), 60)
        qtd, unidade = medidas.converter(medida, tipo)
        lista.append({
            "nome": traduzir(nome),
            "quantidade": qtd,
            "unidade": unidade,
            "texto": medidas.texto(qtd, unidade),
            "original": (medida + " " + nome).strip(),
            "nomeOriginal": nome,
            "fotoUrl": url_foto_ingrediente(nome),
        })
    return lista


def previa(fonte, id_externo, nome, foto_url, categoria, ingredientes_):
    return {
        "fonte": fonte,
        "idExterno": _texto(id_externo, 20),
        "nome": _texto(nome),
        "fotoUrl": str(foto_url or ""),
        "categoria": categoria,
        "ingredientes": ingredientes_,
    }
