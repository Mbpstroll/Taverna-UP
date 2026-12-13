// Um ingrediente na grade da receita: foto (ou inicial) em cima, quantidade e nome embaixo.
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: b
    property var ingrediente
    // Etapa 3: {estado: tem|confira|pouco|falta, texto} vindo da cozinha
    property var disp: ({})
    readonly property string estado: disp.estado || ""
    spacing: 6

    Item {
        Layout.alignment: Qt.AlignHCenter
        Layout.preferredWidth: 96
        Layout.preferredHeight: 96
        MarcaItem {
            anchors.fill: parent
            nome: b.ingrediente.nome || ""
            foto: b.ingrediente.foto || ""
            opacity: b.estado === "falta" ? 0.55 : 1   // só a foto fica apagada, a marca não
        }

        // marca no canto: ✓ tem, ? confira, ! pouco, ✕ falta
        Rectangle {
            objectName: "marcaEstado"
            visible: b.estado !== ""
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            width: 28
            height: 28
            radius: 14
            color: b.estado === "tem" ? Tema.ok : b.estado === "confira" ? Tema.semTexto
                 : b.estado === "pouco" ? Tema.vencendo : Tema.vencido
            border.color: "#FFF8EA"
            border.width: 2
            Text {
                anchors.centerIn: parent
                text: b.estado === "tem" ? "✓" : b.estado === "confira" ? "?" : b.estado === "pouco" ? "!" : "✕"
                color: "#FFFFFF"
                font.pixelSize: 15
                font.bold: true
            }
        }
    }
    Text {
        Layout.fillWidth: true
        visible: b.ingrediente.texto !== ""
        text: b.ingrediente.texto
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        color: Tema.textoSuave
        font.pixelSize: Tema.fontePequena + 1
        font.bold: true
    }
    Text {
        Layout.fillWidth: true
        text: b.ingrediente.nome
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        color: Tema.texto
        font.pixelSize: Tema.fonte
    }
    // "tem 200 de 500 ml", "usa Limão", "confira a quantidade", "falta", "tenho sempre"
    Text {
        Layout.fillWidth: true
        visible: (b.disp.texto || "") !== ""
        text: b.disp.texto || ""
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        wrapMode: Text.WordWrap
        color: b.estado === "tem" ? Tema.okTexto : b.estado === "confira" ? Tema.semTexto
             : b.estado === "pouco" ? Tema.vencendoTexto : Tema.vencidoTexto
        font.pixelSize: Tema.fontePequena
        font.bold: true
    }
}
