// Campo de texto com várias linhas (ex: modo de preparo)
import QtQuick
import QtQuick.Controls
import ".."

TextArea {
    id: a
    color: Tema.texto
    placeholderTextColor: Tema.textoFraco
    selectionColor: Tema.madeiraClara
    selectedTextColor: "#FFFFFF"
    font.pixelSize: Tema.fonte
    wrapMode: TextArea.Wrap
    textFormat: TextEdit.PlainText
    padding: 10
    background: Rectangle {
        radius: 8
        color: "#FFFBF2"
        border.width: a.activeFocus ? 2 : 1
        border.color: a.activeFocus ? Tema.madeiraClara : Tema.papelLinha
    }
}
