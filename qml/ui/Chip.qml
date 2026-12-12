import QtQuick
import QtQuick.Controls
import ".."

AbstractButton {
    id: c
    property string texto: ""
    property bool ativo: false
    property color corAtiva: Tema.madeira
    implicitHeight: 28
    implicitWidth: rotulo.implicitWidth + 20
    hoverEnabled: true
    focusPolicy: Qt.NoFocus
    background: Rectangle {
        radius: 14
        color: c.ativo ? c.corAtiva : (c.hovered ? Tema.papelLinha : Tema.papelEscuro)
        border.color: c.ativo ? c.corAtiva : Tema.papelLinha
        border.width: 1
    }
    contentItem: Text {
        id: rotulo
        text: c.texto
        color: c.ativo ? "#FFFFFF" : Tema.texto
        font.pixelSize: Tema.fontePequena + 1
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
}
