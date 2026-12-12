"""Ponte entre o Python e a tela (QML). Um arquivo por assunto.
Aqui não tem regra: só recebe da tela, chama o módulo certo e devolve."""
from .estoque import PonteEstoque
from .formato import PonteFormato
from .itens import PonteItens
from .receitas import PonteReceitas

__all__ = ["PonteEstoque", "PonteFormato", "PonteItens", "PonteReceitas"]
