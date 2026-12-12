"""Gera o catálogo de remédios offline a partir da planilha da CMED.

Uso:
    python3 ferramentas/catalogo_remedios.py ~/Downloads/xls_conformidade_site_....xlsx

Baixe a "Lista de preços de medicamentos" (preço máximo ao consumidor) em .xlsx no site da
CMED/ANVISA. O resultado vai pra assets/remedios/catalogo.db. Pra atualizar, é só rodar de novo.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from taverna.remedios import arquivo, cmed  # noqa: E402


def main(args):
    if len(args) not in (1, 2):
        print(__doc__)
        return 1
    planilha = os.path.expanduser(args[0])
    destino = args[1] if len(args) == 2 else arquivo.CAMINHO_PADRAO
    try:
        linhas = cmed.ler_planilha(planilha)
        remedios = cmed.filtrar(linhas)
    except (cmed.PlanilhaInvalida, OSError) as e:
        print(f"Erro: {e}")
        return 1
    arquivo.gravar(remedios, destino, planilha)
    tamanho = os.path.getsize(destino) / 1024 / 1024
    print(f"{len(linhas)} linhas na planilha -> {len(remedios)} remédios no catálogo")
    print(f"Salvo em {destino} ({tamanho:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
