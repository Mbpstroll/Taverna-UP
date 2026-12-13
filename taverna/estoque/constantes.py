"""Locais, categorias e unidades do estoque."""

# Quantos dias antes do vencimento um item conta como "vencendo"
DIAS_VENCENDO = 3

# Locais onde item sem validade fica "pra conferir" (B-20) em vez de contar como ok
LOCAIS_CONFERIR = ("botica",)

# Onde aparece o botão "abri" (B-19). A B-01 é só pôr "geladeira" e "despensa" aqui
LOCAIS_ABRIR = ("botica",)

LOCAIS = {
    "geladeira": "Geladeira mágica",
    "despensa": "Despensa",
    "botica": "Botica",
}

CATEGORIAS = {
    "geladeira": ["Laticínios", "Carnes", "Frutas e verduras", "Bebidas", "Congelados", "Molhos", "Sobras", "Outros"],
    "despensa": ["Grãos e massas", "Enlatados", "Temperos", "Doces e lanches", "Bebidas", "Farinhas", "Óleos", "Outros"],
    "botica": ["Remédios", "Vitaminas", "Pomadas", "Primeiros socorros", "Outros"],
}

UNIDADES = ["un", "g", "kg", "ml", "L", "pacote", "caixa", "lata", "garrafa", "cartela", "frasco"]

PLURAIS = {"pacote": "pacotes", "caixa": "caixas", "lata": "latas", "garrafa": "garrafas",
           "cartela": "cartelas", "frasco": "frascos"}
