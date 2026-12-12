"""TheMealDB (comidas). Chave grátis "1"."""
from urllib.parse import quote

from . import comum
from .rede import baixar_json

FONTE = "themealdb"
BASE = "https://www.themealdb.com/api/json/v1/1"

CATEGORIAS = {"dessert": "Sobremesa", "starter": "Entrada", "side": "Entrada", "breakfast": "Lanche"}


def foto_ingrediente(nome):
    return "https://www.themealdb.com/images/ingredients/" + quote(nome) + "-Small.png"


def categoria(item):
    return CATEGORIAS.get((item.get("strCategory") or "").lower(), "Prato principal")


def converter(item):
    return comum.previa(
        FONTE, item.get("idMeal"), item.get("strMeal"), item.get("strMealThumb"),
        categoria(item), comum.ingredientes(item, "comida", 20, foto_ingrediente),
    )


def buscar(termo):
    dados = baixar_json(f"{BASE}/search.php?s={quote(termo.strip())}")
    itens = dados.get("meals") if isinstance(dados, dict) else None
    if not isinstance(itens, list):
        return []
    return [converter(i) for i in itens[: comum.MAX_RESULTADOS] if isinstance(i, dict)]
