// Um item na lista do livro de registros
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: c
    property var item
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
        anchors.margins: 10
        spacing: 6
        MarcaItem {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 72
            Layout.preferredHeight: 72
            nome: c.item.nome
            foto: c.item.foto
        }
        Text {
            Layout.fillWidth: true
            text: c.item.nome
            textFormat: Text.PlainText
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
            color: Tema.texto
            font.pixelSize: Tema.fonte
            font.bold: true
        }
        Text {
            Layout.fillWidth: true
            horizontalAlignment: Text.AlignHCenter
            elide: Text.ElideRight
            color: c.item.semUso ? Tema.textoFraco : Tema.textoSuave
            font.pixelSize: Tema.fontePequena
            text: {
                if (c.item.semUso) return "sem uso"
                const partes = []
                if (c.item.emCasa) partes.push(c.item.emCasa + " em casa")
                if (c.item.receitas) partes.push(c.item.receitas + (c.item.receitas === 1 ? " receita" : " receitas"))
                return partes.join("  ·  ")
            }
        }
        Item { Layout.fillHeight: true }
    }
}
