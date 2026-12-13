// Um item no quadro de avisos
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: linha
    property var item
    property string status: "vencido"

    height: 52
    radius: 8
    color: Tema.fundoStatus(status)
    border.color: Qt.darker(Tema.fundoStatus(status), 1.12)

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 14
        anchors.rightMargin: 14
        spacing: 10
        ColumnLayout {
            spacing: 1
            Layout.fillWidth: true
            Text {
                text: linha.item.nome
                color: Tema.texto
                font.pixelSize: Tema.fonte + 1
                font.bold: true
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                text: linha.item.localNome + "  ·  " + formato.quantidade(linha.item.quantidade, linha.item.unidade)
                color: Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
            }
        }
        // o quadro só informa, sem botões: "venceu ontem", "vence em 2 dias", "não tem validade"
        Text {
            objectName: "prazo_" + linha.item.nome
            text: linha.item.status === "conferir" ? "não tem validade" : linha.item.prazo
            color: Tema.textoStatus(linha.status)
            font.pixelSize: Tema.fonte
            font.bold: true
        }
    }
}
