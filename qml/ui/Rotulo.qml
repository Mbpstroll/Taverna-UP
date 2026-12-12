import QtQuick
import ".."

Text {
    property string texto: ""
    property color cor: Tema.textoSuave
    text: texto
    color: cor
    font.pixelSize: Tema.fontePequena
    font.bold: true
}
