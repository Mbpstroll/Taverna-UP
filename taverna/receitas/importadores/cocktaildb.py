"""TheCocktailDB (drinks). Chave grátis "1"."""
from urllib.parse import quote

from . import comum
from .rede import baixar_json

FONTE = "thecocktaildb"
BASE = "https://www.thecocktaildb.com/api/json/v1/1"


def foto_ingrediente(nome):
    return "https://www.thecocktaildb.com/images/ingredients/" + quote(nome) + "-Small.png"


def categoria(item):
    return "Sem álcool" if (item.get("strAlcoholic") or "").lower().startswith("non") else "Com álcool"


def converter(item):
    return comum.previa(
        FONTE, item.get("idDrink"), item.get("strDrink"), item.get("strDrinkThumb"),
        categoria(item), comum.ingredientes(item, "drink", 15, foto_ingrediente),
    )


def buscar(termo):
    dados = baixar_json(f"{BASE}/search.php?s={quote(termo.strip())}")
    itens = dados.get("drinks") if isinstance(dados, dict) else None
    if not isinstance(itens, list):  # a API manda null (ou texto) quando não acha nada
        return []
    return [converter(i) for i in itens[: comum.MAX_RESULTADOS] if isinstance(i, dict)]
