"""Tira prints do app com dados de exemplo, sem abrir janela.

    python3 ferramentas/captura.py [tela] [saida.png]
    telas: cena, hover, geladeira, despensa, botica, blocos-<local>, alforjes, quadro, compras,
           cesta, lista, lista-concluida, faltando, escolher-lista, hover-cesta,
           drinks, comidas, receita, receita-estoque, drinks-estoque, fiz, editor, importar, livro, item, juntar, sempre-ter, busca, busca-aberta
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ferramentas.janela import Janela  # noqa: E402
from PySide6.QtCore import Q_ARG, QObject, Qt  # noqa: E402


def main():
    tela = sys.argv[1] if len(sys.argv) > 1 else "cena"
    saida = sys.argv[2] if len(sys.argv) > 2 else f"captura-{tela}.png"
    j = Janela()
    if tela in ("geladeira", "despensa", "botica"):
        j.abrir_estoque(tela)
        j.visao("lista")
    elif tela == "conferir-geladeira":  # v0.3.1: item sem data fora da botica
        j.estoque.adicionar("Manteiga", "Laticínios", 1, "un", "geladeira", None)
        j.pontes[0].dadosMudaram.emit()
        j.abrir_estoque("geladeira")
        j.visao("blocos")
    elif tela == "aviso-salvo":  # v0.3.3: aviso flutuante não empurra o botão
        j.abrir_estoque("despensa")
        j.visao("blocos")
        j.objeto("ModalEstoque").setProperty("aviso", "Vodka atualizado.")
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
        from PySide6.QtCore import QMetaObject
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
    elif tela == "fiz":  # "Fiz essa receita": o que sai do estoque
        j.estoque_pra_caipirinha()
        j.abrir_receitas("drink", "detalhe", 1)
        j.por_nome("botaoFiz").clicked.emit()
        j.processar()
    elif tela == "editor":
        j.abrir_receitas("drink", "editor", 1)
    elif tela == "importar":
        m = j.abrir_receitas("drink", "importar")
        j.pontes[2].buscarOnline("drink", "mojito")
        j.esperar(1.0)
    elif tela in ("livro", "item", "juntar"):
        from PySide6.QtCore import QMetaObject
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
    elif tela in ("cesta", "lista", "faltando", "lista-concluida"):  # listas de compras salvas
        from PySide6.QtCore import QMetaObject
        m = j.objeto("ModalListas")
        QMetaObject.invokeMethod(m, "abrir")
        j.processar(3)
        if tela == "cesta":  # uma lista no histórico pra aparecer
            antiga = j.listas.criar("Feira de domingo")
            j.listas.adicionar(antiga, "Arroz", "5", "kg")
            j.listas.comprei(j.listas.itens(antiga)["pendentes"][0]["linhaId"], j.estoque)
            j.pontes[7].dadosMudaram.emit()
        elif tela == "faltando":
            m.setProperty("listaAberta", j.listas.fixa_id())
        else:
            churrasco = [l["id"] for l in j.listas.abertas() if l["nome"] == "Churrasco de sábado"][0]
            m.setProperty("listaAberta", churrasco)
            j.processar(3)
            det = j.objeto("DetalheLista")
            pend = j.listas.itens(churrasco)["pendentes"]
            QMetaObject.invokeMethod(det, "comprar", Q_ARG("QVariant", pend[0]))
            if tela == "lista-concluida":
                for item in j.listas.itens(churrasco)["pendentes"]:
                    QMetaObject.invokeMethod(det, "comprar", Q_ARG("QVariant", item))
        j.processar(3)
    elif tela == "escolher-lista":  # receita aberta: em qual lista pôr o que falta
        j.estoque_pra_caipirinha()
        j.abrir_receitas("drink", "detalhe", 1)
        botao = [o for o in j.todos_itens() if o.objectName() == "botaoPorNaLista" and o.property("visible")][0]
        botao.clicked.emit()
        j.processar(3)
    elif tela == "hover-cesta":
        j.mover_mouse(600, 300)
        j.mover_mouse(985, 470)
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
