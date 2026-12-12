"""Troca o acesso à internet por arquivos de tests/dados, pra testar a importação offline."""
import os

from taverna.receitas import importar
from taverna.receitas.importadores import rede

DADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados")


def _ler(nome):
    with open(os.path.join(DADOS, nome), "rb") as f:
        return f.read()


def baixar_falso(url, limite):
    rede._conferir_url(url)  # mantém a trava de endereço
    if "search.php" in url:
        if "zzz" in url:
            return b'{"drinks": null, "meals": null}'
        if "erro" in url:
            raise rede.ErroRede("Sem conexão com a internet, ou o site não respondeu.")
        return _ler("cocktaildb_mojito.json" if "thecocktaildb" in url else "mealdb_arrabiata.json")
    if "/images/ingredients/" in url:
        if "Soda" in url:  # simula ingrediente sem foto no site
            raise rede.ErroRede("O site respondeu com erro (404).")
        return _ler("ingrediente.png")
    if url.endswith((".jpg", ".jpg/small")):
        return _ler("foto.jpg")
    raise rede.ErroRede("O site respondeu com erro (404).")


def instalar():
    rede.baixar = baixar_falso
    importar.baixar = baixar_falso
