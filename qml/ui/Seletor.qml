import QtQuick
import QtQuick.Controls
import ".."

ComboBox {
    id: cb
    implicitHeight: 38
    font.pixelSize: Tema.fonte
    background: Rectangle {
        radius: 8
        color: "#FFFBF2"
        border.width: cb.activeFocus ? 2 : 1
        border.color: cb.activeFocus ? Tema.madeiraClara : Tema.papelLinha
    }
    contentItem: Text {
        leftPadding: 10
        rightPadding: cb.indicator.width + 4
        text: cb.displayText
        font: cb.font
        color: Tema.texto
        verticalAlignment: Text.AlignVCenter
        elide: Text.ElideRight
    }
    indicator: Text {
        x: cb.width - width - 10
        anchors.verticalCenter: parent.verticalCenter
        text: "▾"
        color: Tema.textoSuave
        font.pixelSize: 14
    }
    delegate: ItemDelegate {
        required property var modelData
        required property int index
        width: ListView.view ? ListView.view.width : 120
        highlighted: cb.highlightedIndex === index
        contentItem: Text {
            text: typeof modelData === "object" && modelData !== null ? modelData[cb.textRole] : modelData
            color: Tema.texto
            font.pixelSize: Tema.fonte
            verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle { color: highlighted ? Tema.papelEscuro : "#FFFBF2" }
    }
    popup: Popup {
        y: cb.height + 2
        width: cb.width
        implicitHeight: Math.min(contentItem.implicitHeight + 2, 280)
        padding: 1
        contentItem: ListView {
            clip: true
            implicitHeight: contentHeight
            model: cb.popup.visible ? cb.delegateModel : null
            currentIndex: cb.highlightedIndex
            ScrollIndicator.vertical: ScrollIndicator {}
        }
        background: Rectangle { color: "#FFFBF2"; border.color: Tema.papelLinha; radius: 8 }
    }
}
