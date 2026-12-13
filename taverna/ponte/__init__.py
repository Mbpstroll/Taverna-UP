"""Ponte entre o Python e a tela (QML). Um arquivo por assunto.
Aqui não tem regra: só recebe da tela, chama o módulo certo e devolve."""
from .alforjes import PonteAlforjes
from .compras import PonteCompras
from .cozinha import PonteCozinha
from .listas import PonteListas
from .estoque import PonteEstoque
from .formato import PonteFormato
from .itens import PonteItens
from .receitas import PonteReceitas

__all__ = ["PonteAlforjes", "PonteCompras", "PonteCozinha", "PonteListas", "PonteEstoque", "PonteFormato", "PonteItens", "PonteReceitas"]
