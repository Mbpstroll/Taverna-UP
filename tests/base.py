"""Coisas comuns dos testes: caminho do projeto e banco em memória."""
import os
import sys
import tempfile

# fotos e banco de teste nunca vão pra pasta de dados de verdade
os.environ["XDG_DATA_HOME"] = tempfile.mkdtemp(prefix="taverna-testes-")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)

from taverna.banco import Banco  # noqa: E402
from taverna.estoque import Estoque  # noqa: E402
from taverna.receitas import Receitas  # noqa: E402

DADOS = os.path.join(RAIZ, "tests", "dados")


_abertos = []


def estoque_vazio():
    banco = Banco(":memory:")
    _abertos.append(banco)
    return Estoque(banco)


def compras_de(estoque):
    """Lista de compras no mesmo banco do estoque (B-02)."""
    from types import SimpleNamespace

    from taverna.compras import Compras
    return Compras(SimpleNamespace(con=estoque.con), estoque.catalogo)


def receitas_vazias():
    banco = Banco(":memory:")
    _abertos.append(banco)
    return Receitas(banco)


def fechar_tudo():
    while _abertos:
        _abertos.pop().fechar()
