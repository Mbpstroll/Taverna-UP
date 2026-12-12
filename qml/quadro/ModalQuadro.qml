// Quadro de avisos: o que venceu e o que vence logo
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Modal {
    id: q
    property var vencidos: []
    property var vencendo: []
    signal abrirLocal(string local, int itemId)

    titulo: "Quadro de avisos"
    subtitulo: (vencidos.length + vencendo.length) === 0
               ? "Nenhum aviso por enquanto"
               : vencidos.length + (vencidos.length === 1 ? " vencido" : " vencidos") + "  ·  " + vencendo.length + " vencendo"
    corDestaque: vencidos.length ? Tema.vencido : (vencendo.length ? Tema.vencendo : Tema.brilho)
    width: Math.min(720, parent ? parent.width * 0.9 : 720)
    height: Math.min(720, parent ? parent.height * 0.88 : 720)

    function recarregar() {
        const a = estoque.alertas()
        vencidos = a.vencidos
        vencendo = a.vencendo
    }
    onAboutToShow: recarregar()

    Connections {
        target: estoque
        function onDadosMudaram() { if (q.visible) q.recarregar() }
    }

    ScrollView {
        anchors.fill: parent
        anchors.margins: 20
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 22

            SecaoAviso {
                Layout.fillWidth: true
                titulo: "Vencidos"
                status: "vencido"
                itens: q.vencidos
                vazio: "Nada vencido. A taverna agradece."
                onAbrir: (local, itemId) => q.abrirLocal(local, itemId)
            }
            SecaoAviso {
                Layout.fillWidth: true
                titulo: "Vencem nos próximos " + estoque.diasVencendo + " dias"
                status: "vencendo"
                itens: q.vencendo
                vazio: "Nada vencendo nos próximos dias."
                onAbrir: (local, itemId) => q.abrirLocal(local, itemId)
            }
            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6
                RowLayout {
                    spacing: 8
                    Rectangle { width: 12; height: 12; radius: 6; color: Tema.madeiraClara }
                    Text { text: "Lista de compras"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
                }
                Text {
                    text: "Chega numa próxima versão."
                    color: Tema.textoFraco
                    font.pixelSize: Tema.fonte
                    Layout.leftMargin: 20
                }
            }
        }
    }
}
