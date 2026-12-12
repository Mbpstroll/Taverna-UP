"""Importação de receitas da internet. Única parte do app que usa rede."""
from . import cocktaildb, mealdb

POR_TIPO = {"drink": cocktaildb, "comida": mealdb}

__all__ = ["POR_TIPO"]
