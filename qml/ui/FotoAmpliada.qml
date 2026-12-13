// Foto grande por cima do modal (clique em qualquer lugar fecha)
import QtQuick
import ".."

Rectangle {
    id: f
    property string fonte: ""
    property string legenda: ""
    visible: false
    color: "#CC2A1A10"
    radius: Tema.raio

    function mostrar(url, texto, nome) {
        fonte = url
        legenda = (nome ? nome + "  ·  " : "") + (texto || "")
        visible = true
    }

    MouseArea { anchors.fill: parent; onClicked: f.visible = false }

    Image {
        id: img
        anchors.centerIn: parent
        width: parent.width * 0.8
        height: parent.height * 0.75
        source: f.visible ? f.fonte : ""
        fillMode: Image.PreserveAspectFit
        asynchronous: true
        sourceSize.width: 1200
    }
    Text {
        anchors.top: img.bottom
        anchors.topMargin: 10
        anchors.horizontalCenter: parent.horizontalCenter
        text: f.legenda
        textFormat: Text.PlainText
        color: "#FFF3DA"
        font.pixelSize: Tema.fonte + 1
        font.bold: true
    }
    Text {
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.margins: 16
        text: "clique pra fechar"
        color: "#E8D6B5"
        font.pixelSize: Tema.fontePequena
    }
}
