// Etiqueta "item novo": avisa que o nome ainda não existe na lista central
import QtQuick
import ".."

Rectangle {
    radius: 8
    color: Tema.vencendoFundo
    implicitWidth: rotulo.implicitWidth + 12
    implicitHeight: 18
    Text { id: rotulo; anchors.centerIn: parent; text: "item novo"; color: Tema.vencendoTexto; font.pixelSize: 11; font.bold: true }
}
