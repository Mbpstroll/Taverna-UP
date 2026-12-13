// Um item do estoque em bloco (visão "Blocos"), no estilo dos cartões de receita
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: c
    property var item
    property bool destacado: false

    // B-04: pisca quando vem da busca rápida (ou do quadro)
    property bool piscar: false
    Rectangle {
        id: brilhoPiscar
        anchors.fill: parent
        anchors.margins: -3
        radius: parent.radius + 3
        color: "transparent"
        border.color: Tema.acao
        border.width: 3
        opacity: 0
        z: 20
        SequentialAnimation on opacity {
            running: brilhoPiscar.parent.piscar
            loops: 3
            alwaysRunToEnd: true
            NumberAnimation { from: 0; to: 1; duration: 260 }
            NumberAnimation { from: 1; to: 0; duration: 360 }
        }
    }
    property bool confirmandoExclusao: false
    readonly property bool acabou: item && item.quantidade <= 0
    readonly property bool podeAbrir: item && estoque.locaisAbrir.indexOf(item.local) >= 0

    signal editar()
    signal abrir()
    signal verFoto(string url, string legenda)

    radius: 10
    color: destacado ? "#F3DDB8" : (mouse.containsMouse ? "#FFF4DF" : "#FFF8EA")
    border.color: destacado || mouse.containsMouse ? Tema.madeiraClara : Tema.papelLinha
    border.width: destacado || mouse.containsMouse ? 2 : 1
    opacity: acabou ? 0.75 : 1

    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: c.editar()
    }

    // faixa da cor da validade em cima, como a barra da lista
    Rectangle {
        anchors.top: parent.top
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.margins: 1
        height: 6
        radius: 4
        color: Tema.corStatus(c.item.status)
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 10
        anchors.topMargin: 14
        spacing: 6

        // foto do item (caixa) ou a inicial
        Item {
            Layout.fillWidth: true
            Layout.preferredHeight: 84
            MarcaItem {
                anchors.centerIn: parent
                width: 84
                height: 84
                nome: c.item.nome || ""
                foto: c.item.foto || ""
            }
            MouseArea {
                anchors.centerIn: parent
                width: 84; height: 84
                enabled: !!c.item.foto
                cursorShape: enabled ? Qt.PointingHandCursor : Qt.ArrowCursor
                onClicked: c.verFoto(c.item.foto, "caixa")
            }
            Botao {
                anchors.top: parent.top
                anchors.right: parent.right
                texto: c.confirmandoExclusao ? "Jogar fora?" : "✕"
                tipo: c.confirmandoExclusao ? "perigo" : "fantasma"
                compacto: true
                width: c.confirmandoExclusao ? implicitWidth : 28
                onClicked: {
                    if (c.confirmandoExclusao) estoque.remover(c.item.id)
                    else { c.confirmandoExclusao = true; confirmaTimer.restart() }
                }
                ToolTip.visible: hovered && !c.confirmandoExclusao; ToolTip.text: "Excluir"; ToolTip.delay: 500
            }
        }

        Text {
            objectName: "nomeCartao"
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            text: c.item.nome
            textFormat: Text.PlainText
            color: Tema.texto
            font.pixelSize: Tema.fonte + 1
            font.bold: true
            elide: Text.ElideRight
        }
        Text {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            text: c.item.principio || c.item.categoria
            color: Tema.textoSuave
            font.pixelSize: Tema.fontePequena
            elide: Text.ElideRight
        }
        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            radius: 11
            color: Tema.fundoStatus(c.item.status)
            implicitWidth: prazo.implicitWidth + 18
            implicitHeight: 22
            Text {
                id: prazo
                anchors.centerIn: parent
                text: (c.item.status === "conferir" ? "?  " : "") + c.item.prazo
                color: Tema.textoStatus(c.item.status)
                font.pixelSize: Tema.fontePequena
                font.bold: true
            }
        }

        Item { Layout.fillHeight: true }

        ControleQuantidade {
            Layout.alignment: Qt.AlignHCenter
            item: c.item
        }
        Botao {
            visible: c.podeAbrir
            Layout.alignment: Qt.AlignHCenter
            texto: c.item.abertoEm ? "Aberto em " + formato.dataCurta(c.item.abertoEm).slice(0, 5) : "Abri"
            tipo: c.item.abertoEm ? "fantasma" : "suave"
            compacto: true
            onClicked: c.abrir()
        }
    }

    Timer { id: confirmaTimer; interval: 3000; onTriggered: c.confirmandoExclusao = false }
}
