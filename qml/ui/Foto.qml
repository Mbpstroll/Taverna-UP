// Foto com cantos arredondados e um aviso quando não tem imagem
import QtQuick
import ".."

Rectangle {
    id: f
    property string fonte: ""          // URL file://
    property string semFoto: "Sem foto"
    radius: 8
    color: Tema.papelEscuro
    clip: true

    Image {
        id: img
        anchors.fill: parent
        anchors.margins: 0
        source: f.fonte
        fillMode: Image.PreserveAspectCrop
        asynchronous: true
        sourceSize.width: Math.max(1, Math.ceil(f.width * 1.5))
        visible: status === Image.Ready
    }
    Text {
        anchors.centerIn: parent
        visible: img.status !== Image.Ready
        text: f.semFoto
        color: Tema.textoFraco
        font.pixelSize: Tema.fontePequena + 1
    }
}
