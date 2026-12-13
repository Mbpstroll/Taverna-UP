"""Tira prints do app com dados de exemplo, sem abrir janela.

    python3 ferramentas/captura.py [tela] [saida.png]
    telas: cena, hover, geladeira, despensa, botica, blocos-<local>, alforjes, quadro, compras,
           drinks, comidas, receita, receita-estoque, drinks-estoque, editor, importar, livro, item, juntar, sempre-ter, busca, busca-aberta
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ferramentas.janela import Janela  # noqa: E402
from PySide6.QtCore import QObject, Qt  # noqa: E402


def main():
    tela = sys.argv[1] if len(sys.argv) > 1 else "cena"
    saida = sys.argv[2] if len(sys.argv) > 2 else f"captura-{tela}.png"
    j = Janela()
    if tela in ("geladeira", "despensa", "botica"):
        j.abrir_estoque(tela)
        j.visao("lista")
    elif tela.startswith("blocos-"):  # blocos-geladeira, blocos-botica...
        j.abrir_estoque(tela.split("-", 1)[1])
        j.visao("blocos")
    elif tela == "alforjes":
        m = j.abrir_estoque("botica")
        j.objeto("ModalEstoque").setProperty("aba", "alforjes")
        j.processar()
    elif tela == "quadro":
        j.abrir_quadro()
    elif tela == "compras":  # quadro rolado até a lista de compras (B-02)
        j.abrir_quadro()
        j.rolar_quadro_ate_o_fim()
    elif tela == "sempre-ter":  # livro: leite com mínimo (B-02)
        from PySide6.QtCore import QMetaObject, Q_ARG
        m = j.objeto("ModalLivro")
        QMetaObject.invokeMethod(m, "abrir")
        QMetaObject.invokeMethod(m, "abrirItem", Q_ARG("QVariant", j.catalogo.achar("Leite")))
        j.processar()
    elif tela in ("busca", "busca-aberta"):  # B-04
        j.busca_rapida("lei")
        if tela == "busca-aberta":
            j.tecla(Qt.Key_Return)
            j.esperar(0.35)  # pega o item no meio da piscada
    elif tela == "drinks":
        j.abrir_receitas("drink")
    elif tela == "comidas":
        j.abrir_receitas("comida")
    elif tela == "receita":
        j.abrir_receitas("drink", "detalhe", 1)
    elif tela in ("receita-estoque", "drinks-estoque"):  # Etapa 3: Caipirinha com estados misturados
        j.estoque_pra_caipirinha()
        if tela == "receita-estoque":
            j.abrir_receitas("drink", "detalhe", 1)
        else:
            j.abrir_receitas("drink")
    elif tela == "editor":
        j.abrir_receitas("drink", "editor", 1)
    elif tela == "importar":
        m = j.abrir_receitas("drink", "importar")
        j.pontes[2].buscarOnline("drink", "mojito")
        j.esperar(1.0)
    elif tela in ("livro", "item", "juntar"):
        from PySide6.QtCore import QMetaObject, Q_ARG
        m = j.objeto("ModalLivro")
        QMetaObject.invokeMethod(m, "abrir")
        if tela != "livro":
            QMetaObject.invokeMethod(m, "abrirItem", Q_ARG("QVariant", j.catalogo.achar("Limão")))
        if tela == "juntar":
            m.setProperty("modo", "juntar")
            d = [o for o in m.findChildren(QObject) if o.metaObject().className().startswith("JuntarItens")][0]
            a = j.pontes[3].obter(j.catalogo.achar("Limão"))
            QMetaObject.invokeMethod(d, "comecar", Q_ARG("QVariant", a), Q_ARG("QVariant", j.catalogo.resolver("Limão taiti")))
        j.processar()
    elif tela == "hover-livro":
        j.mover_mouse(600, 300)
        j.mover_mouse(803, 190)
    elif tela == "novo":
        j.abrir_estoque("despensa")
        j.abrir_formulario()
        j.digitar("Farinha de mandioca")
    elif tela == "hover":
        j.mover_mouse(600, 300)
        j.mover_mouse(790, 315)
    j.esperar(0.6)  # deixa as animações de entrada terminarem
    print(j.capturar(saida))
    for aviso in j.avisos_qml:
        print("AVISO QML:", aviso)
    j.fechar()


if __name__ == "__main__":
    main()
