// Uma seção do quadro (Vencidos, Vencendo)
import QtQuick
import QtQuick.Layouts
import ".."

ColumnLayout {
    id: secao
    property string titulo: ""
    property string vazio: ""
    property var itens: []
    property string status: "ok"
    signal abrir(string local, int itemId)

    spacing: 6

    RowLayout {
        spacing: 8
        Rectangle { width: 12; height: 12; radius: 6; color: Tema.corStatus(secao.status) }
        Text { text: secao.titulo; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
    }
    Text {
        visible: secao.itens.length === 0
        text: secao.vazio
        color: Tema.textoFraco
        font.pixelSize: Tema.fonte
        Layout.leftMargin: 20
    }
    Repeater {
        model: secao.itens
        delegate: LinhaAviso {
            required property var modelData
            Layout.fillWidth: true
            item: modelData
            status: secao.status
            onAbrir: secao.abrir(modelData.local, modelData.kitId || modelData.id)
        }
    }
}
