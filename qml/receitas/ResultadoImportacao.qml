// Um resultado da busca na internet, com prévia
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: r
    property var previa
    signal importar()
    signal ver()

    height: 108
    radius: 10
    color: "#FFF8EA"
    border.color: Tema.papelLinha

    RowLayout {
        anchors.fill: parent
        anchors.margins: 8
        spacing: 12
        Foto { Layout.preferredWidth: 92; Layout.preferredHeight: 92; fonte: r.previa.previa }
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            Text {
                Layout.fillWidth: true
                text: r.previa.nome
                textFormat: Text.PlainText
                elide: Text.ElideRight
                color: Tema.texto
                font.pixelSize: Tema.fonte + 1
                font.bold: true
            }
            Text { text: r.previa.categoria + "  ·  " + r.previa.ingredientes.length + " ingredientes"; color: Tema.textoSuave; font.pixelSize: Tema.fontePequena + 1 }
            Text {
                Layout.fillWidth: true
                text: r.previa.ingredientes.map(i => i.nome).join(", ")
                textFormat: Text.PlainText
                elide: Text.ElideRight
                maximumLineCount: 2
                wrapMode: Text.WordWrap
                color: Tema.textoFraco
                font.pixelSize: Tema.fontePequena
            }
        }
        Botao {
            texto: r.previa.jaImportada ? "Ver receita" : "Importar"
            tipo: r.previa.jaImportada ? "suave" : "acao"
            enabled: r.previa.jaImportada || !receitas.ocupado
            onClicked: r.previa.jaImportada ? r.ver() : r.importar()
        }
    }
}
