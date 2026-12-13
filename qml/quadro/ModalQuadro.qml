// Quadro de avisos: o que venceu, o que vence logo e o relatório do boticário
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Modal {
    id: q
    property var vencidos: []
    property var vencendo: []
    property var conferir: []
    property var alforje: []
    property var relatorio: ({})
    property var listasAbertas: []   // resumo das listas de compras (a cesta do mercador)
    readonly property int faltando: listasAbertas.length ? listasAbertas[0].pendentes : 0

    titulo: "Quadro de avisos"
    subtitulo: {
        const avisos = (vencidos.length + vencendo.length) === 0
            ? "Nenhum aviso por enquanto"
            : vencidos.length + (vencidos.length === 1 ? " vencido" : " vencidos") + "  ·  " + vencendo.length + " vencendo"
        return avisos + (faltando ? "  ·  " + faltando + " faltando em casa" : "")
    }
    corDestaque: vencidos.length ? Tema.vencido : (vencendo.length ? Tema.vencendo : Tema.brilho)
    width: Math.min(720, parent ? parent.width * 0.9 : 720)
    height: Math.min(720, parent ? parent.height * 0.88 : 720)

    function recarregar() {
        const a = estoque.alertas()
        vencidos = a.vencidos
        vencendo = a.vencendo
        conferir = a.conferir || []
        alforje = alforjes.pendencias()
        relatorio = estoque.relatorioBoticario()
        listasAbertas = listas.abertas()
    }
    onAboutToShow: recarregar()

    Connections {
        target: estoque
        function onDadosMudaram() { if (q.visible) q.recarregar() }
    }
    Connections {
        target: listas
        function onDadosMudaram() { if (q.visible) q.listasAbertas = listas.abertas() }
    }
    Connections {
        target: alforjes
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

            // B-24: aparece nos primeiros dias do mês, até marcar "Visto"
            RelatorioBoticario {
                Layout.fillWidth: true
                visible: q.relatorio.mostrar === true
                dados: q.relatorio
            }
            SecaoAviso {
                Layout.fillWidth: true
                titulo: "Vencidos"
                status: "vencido"
                itens: q.vencidos
                vazio: "Nada vencido. A taverna agradece."
            }
            SecaoAviso {
                Layout.fillWidth: true
                titulo: "Vencem nos próximos " + estoque.diasVencendo + " dias"
                status: "vencendo"
                itens: q.vencendo
                vazio: "Nada vencendo nos próximos dias."
            }
            // B-21: remédio num alforje que vence antes da volta
            SecaoAviso {
                Layout.fillWidth: true
                visible: q.alforje.length > 0
                titulo: "Alforjes: vencem antes da volta"
                status: "vencendo"
                itens: q.alforje
                vazio: ""
            }
            // B-20: remédios sem data, sem cor de alerta
            SecaoAviso {
                Layout.fillWidth: true
                visible: q.conferir.length > 0
                titulo: "Pra conferir a data"
                status: "conferir"
                itens: q.conferir
                vazio: ""
            }
            // Listas de compras: só o resumo (as listas ficam na cesta do mercador)
            ResumoListas {
                Layout.fillWidth: true
                listas: q.listasAbertas
            }
        }
    }
}
