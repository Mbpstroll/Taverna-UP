"""Tipos e categorias das receitas."""

TIPOS = {
    "drink": {"titulo": "Barman", "subtitulo": "Drinks", "fonte": "thecocktaildb"},
    "comida": {"titulo": "Cozinheiro", "subtitulo": "Comidas", "fonte": "themealdb"},
}

CATEGORIAS = {
    "drink": ["Com álcool", "Sem álcool"],
    "comida": ["Entrada", "Prato principal", "Sobremesa", "Lanche"],
}

# unidades sugeridas no editor de ingredientes
UNIDADES = ["ml", "L", "g", "kg", "un", "xícara", "colher (sopa)", "colher (chá)", "pitada", "pingo",
            "fatia", "dente", "folha", "ramo", "lata", "a gosto", "pra decorar", "completar"]

FONTES = {
    "manual": "",
    "thecocktaildb": "TheCocktailDB",
    "themealdb": "TheMealDB",
}
