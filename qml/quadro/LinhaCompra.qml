// Um item da lista de compras (B-02)
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: linha
    property var item
    signal guardar()

    height: 52
    radius: 8
    color: item.acabou ? Tema.vencidoFundo : (item.automatico ? Tema.vencendoFundo : Tema.papelEscuro)
    border.color: Qt.darker(color, 1.12)

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 8
        spacing: 10
        MarcaItem { Layout.preferredWidth: 34; Layout.preferredHeight: 34; nome: linha.item.nome; foto: linha.item.foto }
        ColumnLayout {
            spacing: 1
            Layout.fillWidth: true
            Text {
                text: linha.item.nome
                textFormat: Text.PlainText
                color: Tema.texto
                font.pixelSize: Tema.fonte + 1
                font.bold: true
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                text: (linha.item.automatico ? "sempre ter em casa  ·  " : "") + (linha.item.texto || linha.item.localNome)
                textFormat: Text.PlainText
                color: linha.item.acabou ? Tema.vencidoTexto : Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
        }
        Botao {
            objectName: "guardar_" + linha.item.nome
            texto: "Guardar"
            tipo: "suave"
            compacto: true
            onClicked: linha.guardar()
            ToolTip.visible: hovered
            ToolTip.delay: 400
            ToolTip.text: "Comprou? Guarde em " + linha.item.localNome + " e ele sai da lista"
        }
        Botao {
            visible: !linha.item.automatico
            texto: "✓ Comprei"
            tipo: "suave"
            compacto: true
            onClicked: compras.comprei(linha.item.itemId)
            ToolTip.visible: hovered
            ToolTip.delay: 400
            ToolTip.text: "Tira da lista sem guardar no estoque"
        }
    }
}
