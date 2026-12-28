#!/usr/bin/env python3
"""Taverna UP: ponto de entrada.

    taverna-up            abre o app
    taverna-up --avisar   só mostra a notificação de vencimentos (usado ao ligar o PC)
"""
import json
import os
import sys

APP_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP_DIR)


def versao():
    try:
        with open(os.path.join(APP_DIR, "VERSION"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return "?"


def abrir_app():
    from PySide6.QtCore import QUrl
    from PySide6.QtGui import QGuiApplication, QIcon
    from PySide6.QtQml import QQmlApplicationEngine
    from PySide6.QtQuickControls2 import QQuickStyle

    from taverna.banco import Banco
    from taverna.estoque import Estoque
    from taverna.itens import Catalogo
    from taverna.alforjes import Alforjes
    from taverna.compras import Compras
    from taverna.cozinha import Disponibilidade, Fazer
    from taverna.compras.listas import Listas
    from taverna.ponte import PonteAlforjes, PonteCompras, PonteCozinha, PonteEstoque, PonteListas, PonteFormato, PonteItens, PonteReceitas
    from taverna.receitas import Receitas
    from taverna.receitas.importar import Importador
    from taverna.remedios.consulta import Remedios, preencher_principios

    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Taverna UP")
    app.setOrganizationName("Taverna UP")  # preferências da tela (ex: lista ou blocos) em ~/.config/Taverna UP/
    app.setApplicationVersion(versao())
    app.setDesktopFileName("taverna-up")
    icone = os.path.join(APP_DIR, "assets", "icon.png")
    if os.path.exists(icone):
        app.setWindowIcon(QIcon(icone))

    banco = Banco()
    catalogo = Catalogo(banco)
    remedios = Remedios()
    preencher_principios(banco.con, remedios)
    estoque = Estoque(banco, catalogo, remedios)
    ponte_estoque = PonteEstoque(estoque)
    ponte_formato = PonteFormato()
    receitas = Receitas(banco, catalogo)
    importador = Importador(receitas)
    disponibilidade = Disponibilidade(banco)
    ponte_receitas = PonteReceitas(receitas, importador, disponibilidade)
    ponte_itens = PonteItens(catalogo, remedios)
    # mudou algo no livro (nome, foto, juntar): estoque e receitas se atualizam
    ponte_alforjes = PonteAlforjes(Alforjes(banco))
    ponte_itens.dadosMudaram.connect(ponte_estoque.dadosMudaram)
    ponte_alforjes.dadosMudaram.connect(ponte_estoque.dadosMudaram)  # mexer no alforje muda a botica
    ponte_itens.dadosMudaram.connect(ponte_receitas.dadosMudaram)
    # lista de compras (B-02): muda quando o estoque ou o livro mudam
    lista_compras = Compras(banco, catalogo)
    ponte_compras = PonteCompras(lista_compras)
    ponte_estoque.dadosMudaram.connect(ponte_compras.dadosMudaram)
    ponte_itens.dadosMudaram.connect(ponte_compras.dadosMudaram)
    # Etapa 3: o "dá pra fazer" muda quando estoque, receitas ou livro mudam (só recebe: sem ciclo)
    # listas de compras salvas: mudam com estoque, livro, mínimo e receitas; o Comprei avisa o estoque (num sentido só)
    listas = Listas(banco, catalogo, lista_compras)
    ponte_listas = PonteListas(listas, estoque)
    for origem in (ponte_estoque, ponte_itens, ponte_compras):
        origem.dadosMudaram.connect(ponte_listas.dadosMudaram)
    ponte_listas.estoqueMudou.connect(ponte_estoque.dadosMudaram)
    ponte_cozinha = PonteCozinha(disponibilidade, listas, Fazer(banco, disponibilidade))
    for origem in (ponte_estoque, ponte_receitas, ponte_itens):
        origem.dadosMudaram.connect(ponte_cozinha.mudou)
    ponte_cozinha.comprasMudou.connect(ponte_listas.dadosMudaram)
    ponte_cozinha.estoqueMudou.connect(ponte_estoque.dadosMudaram)

    engine = QQmlApplicationEngine()
    ctx = engine.rootContext()
    ctx.setContextProperty("estoque", ponte_estoque)
    ctx.setContextProperty("formato", ponte_formato)
    ctx.setContextProperty("receitas", ponte_receitas)
    ctx.setContextProperty("itens", ponte_itens)
    ctx.setContextProperty("alforjes", ponte_alforjes)
    ctx.setContextProperty("compras", ponte_compras)
    ctx.setContextProperty("cozinha", ponte_cozinha)
    ctx.setContextProperty("listas", ponte_listas)
    ctx.setContextProperty("versaoApp", versao())
    # O cenário fica numa pasta própria: trocar a arte (ou pelo 3D) não mexe no resto
    pasta_cena = os.path.join(APP_DIR, "assets", "scene")
    with open(os.path.join(pasta_cena, "hotspots.json"), encoding="utf-8") as f:
        ctx.setContextProperty("cenarioDados", json.load(f))
    ctx.setContextProperty("pastaCenario", QUrl.fromLocalFile(pasta_cena + "/"))

    engine.load(QUrl.fromLocalFile(os.path.join(APP_DIR, "qml", "Main.qml")))
    if not engine.rootObjects():
        return 1
    codigo = app.exec()
    del engine
    importador.fechar()
    remedios.fechar()
    banco.fechar()
    return codigo


def main():
    if "--avisar" in sys.argv:
        from taverna.avisos import avisar
        return avisar()
    return abrir_app()


if __name__ == "__main__":
    sys.exit(main())
