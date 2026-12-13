// B-24: relatório do boticário no quadro de avisos (primeiros dias do mês, até marcar "Visto")
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: rel
    objectName: "relatorioBoticario"
    property var dados: ({})
    signal abrir(string local, int itemId)

    readonly property var vencem: dados.vencem || []
    readonly property var parados: dados.parados || []

    implicitHeight: coluna.implicitHeight + 28
    radius: 10
    color: Tema.papel
    border.color: Tema.papelLinha
    border.width: 2

    ColumnLayout {
        id: coluna
        anchors.fill: parent
        anchors.margins: 14
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            spacing: 10
            ColumnLayout {
                spacing: 2
                Text {
                    text: "Relatório do boticário: " + (rel.dados.mes || "")
                    color: Tema.texto
                    font.pixelSize: Tema.fonte + 3
                    font.bold: true
                }
                Text {
                    text: "Uma olhada na botica pro mês que começa."
                    color: Tema.textoSuave
                    font.pixelSize: Tema.fonte
                }
            }
            Item { Layout.fillWidth: true }
            Botao {
                objectName: "botaoRelatorioVisto"
                texto: "Visto"
                tipo: "suave"
                compacto: true
                onClicked: estoque.marcarRelatorioVisto()
            }
        }
        SecaoAviso {
            Layout.fillWidth: true
            visible: rel.vencem.length > 0
            titulo: "Vencem até o fim de " + (rel.dados.mesSeguinte || "")
            status: "ok"
            itens: rel.vencem
            vazio: ""
            onAbrir: (local, itemId) => rel.abrir(local, itemId)
        }
        SecaoAviso {
            Layout.fillWidth: true
            visible: rel.parados.length > 0
            titulo: "Parados há " + (rel.dados.mesesParado || 6) + " meses ou mais"
            status: "conferir"
            itens: rel.parados
            vazio: ""
            onAbrir: (local, itemId) => rel.abrir(local, itemId)
        }
    }
}
