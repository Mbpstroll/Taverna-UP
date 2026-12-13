"""Tipos, unidades e fontes das receitas."""

TIPOS = {
    "drink": {"titulo": "Barman", "subtitulo": "Drinks", "fonte": "thecocktaildb"},
    "comida": {"titulo": "Cozinheiro", "subtitulo": "Comidas", "fonte": "themealdb"},
}

# As categorias ficam no banco (B-27): as de fábrica entram na migração 7 e podem ser renomeadas

# unidades sugeridas no editor de ingredientes
UNIDADES = ["ml", "L", "g", "kg", "un", "xícara", "colher (sopa)", "colher (chá)", "pitada", "pingo",
            "fatia", "dente", "folha", "ramo", "lata", "a gosto", "pra decorar", "completar"]

FONTES = {
    "manual": "",
    "thecocktaildb": "TheCocktailDB",
    "themealdb": "TheMealDB",
}
