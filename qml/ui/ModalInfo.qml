// Modal simples com um texto e um botão (ex: "em breve")
import QtQuick
import QtQuick.Layouts
import ".."


Modal {
    id: e
    property string texto: ""
    width: Math.min(460, parent ? parent.width * 0.9 : 460)
    height: 250

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 22
        spacing: 16
        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            text: e.texto
            color: Tema.texto
            font.pixelSize: Tema.fonte + 1
            lineHeight: 1.2
        }
        Item { Layout.fillHeight: true }
        Botao { texto: "Beleza"; Layout.alignment: Qt.AlignRight; onClicked: e.close() }
    }
}
