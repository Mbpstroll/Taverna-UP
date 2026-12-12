// Base dos modais: pergaminho com cabeçalho de madeira
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Popup {
    id: modal
    property string titulo: ""
    property string subtitulo: ""
    property color corDestaque: Tema.brilho
    default property alias conteudo: corpo.data

    parent: Overlay.overlay
    anchors.centerIn: parent
    modal: true
    focus: true
    padding: 0
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside

    Overlay.modal: Rectangle { color: "#99000000" }

    enter: Transition {
        NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 140 }
        NumberAnimation { property: "scale"; from: 0.96; to: 1; duration: 140; easing.type: Easing.OutCubic }
    }
    exit: Transition {
        NumberAnimation { property: "opacity"; from: 1; to: 0; duration: 100 }
    }

    background: Rectangle {
        color: Tema.papel
        radius: Tema.raio + 4
        border.color: Tema.madeira
        border.width: 3
    }

    contentItem: ColumnLayout {
        spacing: 0

        Rectangle {
            Layout.fillWidth: true
            Layout.preferredHeight: 64
            color: Tema.madeira
            radius: Tema.raio + 2
            // canto de baixo reto
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: parent.radius; color: parent.color }
            Rectangle { anchors.bottom: parent.bottom; width: parent.width; height: 3; color: modal.corDestaque }

            ColumnLayout {
                    anchors.left: parent.left
                    anchors.right: fechar.left
                    anchors.leftMargin: 22
                    anchors.rightMargin: 12
                    anchors.verticalCenter: parent.verticalCenter
                    spacing: 0
                    Text {
                        text: modal.titulo
                        color: Tema.madeiraTexto
                        font.pixelSize: Tema.fonteTitulo
                        font.bold: true
                    }
                    Text {
                        visible: text !== ""
                        text: modal.subtitulo
                        color: "#F1D9B5"
                        font.pixelSize: Tema.fontePequena + 1
                    }
            }
            Botao {
                id: fechar
                texto: "✕"
                tipo: "madeira"
                width: 38
                anchors.right: parent.right
                anchors.rightMargin: 12
                anchors.verticalCenter: parent.verticalCenter
                onClicked: modal.close()
                ToolTip.visible: hovered
                ToolTip.text: "Fechar (Esc)"
            }
        }

        Item {
            id: corpo
            Layout.fillWidth: true
            Layout.fillHeight: true
        }
    }
}
