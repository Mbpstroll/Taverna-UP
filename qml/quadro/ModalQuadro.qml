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
    property var paraComprar: []   // B-02
    signal abrirLocal(string local, int itemId)
    signal guardarItem(string local, string nome, real quantidade, string unidade)

    titulo: "Quadro de avisos"
    subtitulo: {
        const avisos = (vencidos.length + vencendo.length) === 0
            ? "Nenhum aviso por enquanto"
            : vencidos.length + (vencidos.length === 1 ? " vencido" : " vencidos") + "  ·  " + vencendo.length + " vencendo"
        return avisos + (paraComprar.length ? "  ·  " + paraComprar.length + " na lista de compras" : "")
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
        paraComprar = compras.listar().itens
    }
    onAboutToShow: recarregar()

    Connections {
        target: estoque
        function onDadosMudaram() { if (q.visible) q.recarregar() }
    }
    Connections {
        target: compras
        function onDadosMudaram() { if (q.visible) q.paraComprar = compras.listar().itens }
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
                onAbrir: (local, itemId) => q.abrirLocal(local, itemId)
            }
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
            // B-21: remédio num alforje que vence antes da volta
            SecaoAviso {
                Layout.fillWidth: true
                visible: q.alforje.length > 0
                titulo: "Alforjes: vencem antes da volta"
                status: "vencendo"
                itens: q.alforje
                vazio: ""
                onAbrir: (local, itemId) => q.abrirLocal("alforje", itemId)
            }
            // B-20: remédios sem data, sem cor de alerta
            SecaoAviso {
                Layout.fillWidth: true
                visible: q.conferir.length > 0
                titulo: "Remédios pra conferir a data"
                status: "conferir"
                itens: q.conferir
                vazio: ""
                onAbrir: (local, itemId) => q.abrirLocal(local, itemId)
            }
            // B-02: abaixo do mínimo entra sozinho; dá pra pôr à mão
            ListaCompras {
                id: listaCompras
                Layout.fillWidth: true
                linhas: q.paraComprar
                onGuardar: (local, nome, qtd, unidade) => q.guardarItem(local, nome, qtd, unidade)
            }
        }
    }
}
