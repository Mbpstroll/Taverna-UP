// Um item no quadro de avisos
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: linha
    property var item
    property string status: "vencido"
    property bool confirmando: false
    signal abrir()

    height: 52
    radius: 8
    color: Tema.fundoStatus(status)
    border.color: Qt.darker(Tema.fundoStatus(status), 1.12)

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 14
        anchors.rightMargin: 8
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
        Text { text: linha.item.prazo; color: Tema.textoStatus(linha.status); font.pixelSize: Tema.fonte; font.bold: true }
        Botao { texto: "Abrir"; tipo: "suave"; compacto: true; onClicked: linha.abrir() }
        Botao {
            visible: linha.status === "vencido"
            texto: linha.confirmando ? "Certeza?" : "Jogar fora"
            tipo: "perigo"
            compacto: true
            onClicked: {
                if (linha.confirmando) estoque.remover(linha.item.id)
                else { linha.confirmando = true; timerConfirma.restart() }
            }
        }
    }
    Timer { id: timerConfirma; interval: 3000; onTriggered: linha.confirmando = false }
}
