"""Constantes da ligação estoque x receitas (Etapa 3)."""

# Só esses locais contam como "tem em casa" pras receitas (botica e alforjes não contam)
LOCAIS_RECEITA = ("geladeira", "despensa")

# Medidas que não dá pra comparar: basta ter algum em casa
UNIDADES_A_GOSTO = {"a gosto", "pitada", "pingo", "gota", "pra decorar", "completar", "um fio", "pra servir"}

# Unidades da receita que contam como "un" (a importação traz "juice of 1 lemon" como "un (só o suco)")
UNIDADES_UN = {"", "un", "un (só o suco)", "unidade", "unidades"}

FOLGA = 1e-9  # conta com número quebrado (0,1 + 0,2)
