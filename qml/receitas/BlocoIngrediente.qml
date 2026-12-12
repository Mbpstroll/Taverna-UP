// Um ingrediente na grade da receita: foto (ou inicial) em cima, quantidade e nome embaixo.
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: b
    property var ingrediente
    spacing: 6

    MarcaItem {
        Layout.alignment: Qt.AlignHCenter
        Layout.preferredWidth: 96
        Layout.preferredHeight: 96
        nome: b.ingrediente.nome || ""
        foto: b.ingrediente.foto || ""
    }
    Text {
        Layout.fillWidth: true
        visible: b.ingrediente.texto !== ""
        text: b.ingrediente.texto
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        color: Tema.textoSuave
        font.pixelSize: Tema.fontePequena + 1
        font.bold: true
    }
    Text {
        Layout.fillWidth: true
        text: b.ingrediente.nome
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        color: Tema.texto
        font.pixelSize: Tema.fonte
    }
}
