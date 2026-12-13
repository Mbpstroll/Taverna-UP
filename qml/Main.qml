import QtQuick
import QtQuick.Controls
import QtQuick.Window
import "."
import "ui"
import "cenario"
import "estoque"
import "quadro"
import "receitas"
import "livro"
import "busca"
import "listas"

ApplicationWindow {
    id: janela
    title: "Taverna UP"
    visible: true
    color: Tema.fundo
    width: Math.min(1200, Screen.desktopAvailableWidth * 0.9)
    height: Math.min(1000, Screen.desktopAvailableHeight * 0.9)
    minimumWidth: 760
    minimumHeight: 620

    // estado de cada objeto do cenário, calculado no Python
    property var estados: ({})

    // a cesta do mercador pulsa quando a "Faltando em casa" tem item
    function atualizar() { estados = Object.assign({}, estoque.estadosCenario(), listas.estadoCenario()) }

    Component.onCompleted: atualizar()

    Connections {
        target: estoque
        function onDadosMudaram() { janela.atualizar() }
    }
    Connections {
        target: listas
        function onDadosMudaram() { janela.atualizar() }
    }

    // As datas mudam sozinhas (virada do dia), então confere de tempos em tempos
    Timer { interval: 5 * 60 * 1000; running: true; repeat: true; onTriggered: janela.atualizar() }

    Shortcut { sequence: "Ctrl+Q"; onActivated: Qt.quit() }
    // B-04: busca rápida em qualquer tela
    Shortcut { sequence: "Ctrl+K"; context: Qt.ApplicationShortcut; onActivated: buscaRapida.abrir() }

    Cenario {
        id: cena
        anchors.fill: parent
        dados: cenarioDados
        estados: janela.estados
        onObjetoClicado: hotspot => {
            if (hotspot.action === "estoque") modalEstoque.abrirEm(hotspot.location, 0)
            else if (hotspot.action === "quadro") modalQuadro.open()
            else if (hotspot.action === "receitas") modalReceitas.abrir(hotspot.tipo)
            else if (hotspot.action === "livro") modalLivro.abrir()
            else if (hotspot.action === "listas") modalListas.abrir()
            else {
                modalInfo.titulo = hotspot.label
                modalInfo.texto = hotspot.mensagem || "Em breve."
                modalInfo.open()
            }
        }
    }

    // Plaquinha do nome do app
    Rectangle {
        x: 16; y: 16
        width: nomeApp.implicitWidth + 28
        height: 40
        radius: 10
        color: "#CC2A1A0E"
        border.color: "#806E3D1F"
        Row {
            id: nomeApp
            anchors.centerIn: parent
            spacing: 8
            Text { text: "Taverna UP"; color: Tema.madeiraTexto; font.pixelSize: 17; font.bold: true }
            Text { text: "v" + versaoApp; color: "#C9AE8A"; font.pixelSize: 12; anchors.baseline: parent.children[0].baseline }
        }
    }

    Text {
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottomMargin: 12
        text: "Clique nos objetos da taverna  ·  Ctrl+K busca qualquer item"
        color: "#B8A584"
        font.pixelSize: 13
    }

    ModalEstoque { id: modalEstoque }
    ModalQuadro {
        id: modalQuadro
    }
    ModalReceitas { id: modalReceitas }
    ModalLivro { id: modalLivro }
    ModalInfo { id: modalInfo }
    ModalListas { id: modalListas }
    BuscaRapida {
        id: buscaRapida
        onEscolhido: (local, itemId, nome) => {
            for (const m of [modalQuadro, modalReceitas, modalLivro, modalInfo, modalListas]) m.close()
            modalEstoque.abrirBuscado(local, itemId, nome)
        }
    }
}
