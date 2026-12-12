import QtQuick
import QtQuick.Controls
import ".."

TextField {
    id: f
    property bool invalido: false
    implicitHeight: 38
    color: Tema.texto
    placeholderTextColor: Tema.textoFraco
    selectionColor: Tema.madeiraClara
    selectedTextColor: "#FFFFFF"
    font.pixelSize: Tema.fonte
    leftPadding: 10
    rightPadding: 10
    background: Rectangle {
        radius: 8
        color: "#FFFBF2"
        border.width: f.activeFocus || f.invalido ? 2 : 1
        border.color: f.invalido ? Tema.vencido : (f.activeFocus ? Tema.madeiraClara : Tema.papelLinha)
    }
}
