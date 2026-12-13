// Cartão de uma receita na lista
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: c
    property var receita
    signal abrir()

    radius: 10
    color: mouse.containsMouse ? "#FFF4DF" : "#FFF8EA"
    border.color: mouse.containsMouse ? Tema.madeiraClara : Tema.papelLinha
    border.width: mouse.containsMouse ? 2 : 1

    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        cursorShape: Qt.PointingHandCursor
        onClicked: c.abrir()
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 6

        Foto {
            Layout.fillWidth: true
            Layout.preferredHeight: width * 0.72
            fonte: c.receita.foto

            // Etapa 3: dá pra fazer com o que tem em casa? Só o símbolo: ✓ verde ou ✕ vermelho
            Rectangle {
                objectName: "seloDisponivel"
                readonly property var disp: c.receita.disponivel || ({ estado: "vazia", faltam: 0 })
                visible: disp.estado !== "vazia"
                anchors.left: parent.left
                anchors.bottom: parent.bottom
                anchors.margins: 6
                width: 28
                height: 28
                radius: 14
                color: disp.estado === "da" ? Tema.ok : Tema.vencido
                border.color: "#FFF8EA"
                border.width: 2
                Text {
                    anchors.centerIn: parent
                    text: parent.disp.estado === "da" ? "✓" : "✕"
                    color: "#FFFFFF"
                    font.pixelSize: 15
                    font.bold: true
                }
            }
            Rectangle {
                anchors.top: parent.top
                anchors.right: parent.right
                anchors.margins: 6
                width: 32
                height: 32
                radius: 16
                color: estrela.containsMouse ? "#FFFFFF" : "#E6FFF8EA"
                border.color: Tema.papelLinha
                Text {
                    anchors.centerIn: parent
                    text: c.receita.favorita ? "★" : "☆"
                    color: c.receita.favorita ? "#C98A00" : Tema.textoSuave
                    font.pixelSize: 18
                }
                MouseArea {
                    id: estrela
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: receitas.alternarFavorita(c.receita.id)
                }
            }
        }
        Text {
            Layout.fillWidth: true
            text: c.receita.nome
            textFormat: Text.PlainText
            color: Tema.texto
            font.pixelSize: Tema.fonte + 1
            font.bold: true
            elide: Text.ElideRight
            maximumLineCount: 2
            wrapMode: Text.WordWrap
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 6
            Text {
                Layout.fillWidth: true
                text: c.receita.categoria
                color: Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
                elide: Text.ElideRight
            }
            Rectangle {
                visible: !c.receita.temPreparo
                radius: 8
                color: Tema.vencendoFundo
                implicitWidth: tag.implicitWidth + 12
                implicitHeight: 18
                Text { id: tag; anchors.centerIn: parent; text: "falta o preparo"; color: Tema.vencendoTexto; font.pixelSize: 11; font.bold: true }
            }
        }
        Item { Layout.fillHeight: true }
    }
}
