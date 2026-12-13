// − [quantidade] + : usado na linha (lista) e no cartão (blocos)
import QtQuick
import QtQuick.Controls
import ".."
import "../ui"

Row {
    id: q
    property var item
    readonly property bool acabou: item && item.quantidade <= 0
    spacing: 4

    Botao {
        texto: "−"; tipo: "suave"; compacto: true; width: 30
        anchors.verticalCenter: parent.verticalCenter
        enabled: q.item.quantidade > 0
        onClicked: estoque.mudarQuantidade(q.item.id, -1)
        ToolTip.visible: hovered; ToolTip.text: "Usei 1"; ToolTip.delay: 500
    }
    // quantidade em destaque
    Rectangle {
        objectName: "caixaQuantidade"
        anchors.verticalCenter: parent.verticalCenter
        width: Math.max(56, numeroQtd.implicitWidth + 16)
        height: 44
        radius: 8
        color: "#FFFFFF"
        border.color: q.acabou ? Tema.papelLinha : Tema.madeiraClara
        border.width: 1
        Column {
            anchors.centerIn: parent
            spacing: -2
            Text {
                id: numeroQtd
                anchors.horizontalCenter: parent.horizontalCenter
                text: formato.numero(q.item.quantidade)
                color: q.acabou ? Tema.textoFraco : Tema.texto
                font.pixelSize: Tema.fonte + 6
                font.bold: true
            }
            Text {
                anchors.horizontalCenter: parent.horizontalCenter
                text: formato.unidade(q.item.quantidade, q.item.unidade)
                color: Tema.textoSuave
                font.pixelSize: Tema.fontePequena - 1
            }
        }
    }
    Botao {
        texto: "+"; tipo: "suave"; compacto: true; width: 30
        anchors.verticalCenter: parent.verticalCenter
        onClicked: estoque.mudarQuantidade(q.item.id, 1)
        ToolTip.visible: hovered; ToolTip.text: "Mais 1"; ToolTip.delay: 500
    }
}
