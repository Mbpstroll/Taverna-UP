// Resumo das listas de compras no quadro de avisos. Só informa: as listas ficam na cesta do mercador.
import QtQuick
import QtQuick.Layouts
import ".."

ColumnLayout {
    id: rl
    property var listas: []
    spacing: 6

    RowLayout {
        spacing: 8
        Rectangle { width: 12; height: 12; radius: 6; color: Tema.madeiraClara }
        Text { text: "Listas de compras"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
    }
    Repeater {
        model: rl.listas
        delegate: Rectangle {
            required property var modelData
            Layout.fillWidth: true
            height: 40
            radius: 8
            color: modelData.fixa && modelData.pendentes ? Tema.vencendoFundo : Tema.papelEscuro
            border.color: Qt.darker(color, 1.12)
            RowLayout {
                anchors.fill: parent
                anchors.leftMargin: 14
                anchors.rightMargin: 14
                Text {
                    text: modelData.nome
                    textFormat: Text.PlainText
                    color: Tema.texto
                    font.pixelSize: Tema.fonte + 1
                    font.bold: true
                    elide: Text.ElideRight
                    Layout.fillWidth: true
                }
                Text {
                    objectName: "resumoLista_" + modelData.nome
                    text: modelData.resumo
                    color: modelData.fixa && modelData.pendentes ? Tema.vencendoTexto : Tema.textoSuave
                    font.pixelSize: Tema.fonte
                    font.bold: true
                }
            }
        }
    }
    Text {
        text: "As listas ficam na cesta do mercador, na mesa perto da porta."
        color: Tema.textoFraco
        font.pixelSize: Tema.fontePequena
        Layout.leftMargin: 2
    }
}
