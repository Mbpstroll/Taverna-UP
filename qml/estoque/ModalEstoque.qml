// Modal de estoque: usado pela geladeira mágica, despensa e botica
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Modal {
    id: m

    property string local: "geladeira"
    property int destacarId: 0
    // vem pronto do Python: { itens: [...filtrados], contagem: {total, vencido, vencendo, ok} }
    property var dados: ({ itens: [], contagem: { total: 0, vencido: 0, vencendo: 0, ok: 0 } })
    readonly property var contagem: dados.contagem

    titulo: estoque.locais[local] || ""
    subtitulo: {
        const n = contagem.total
        if (n === 0) return "Vazio por enquanto"
        let t = n + (n === 1 ? " item" : " itens")
        if (contagem.vencido) t += "  ·  " + contagem.vencido + (contagem.vencido === 1 ? " vencido" : " vencidos")
        if (contagem.vencendo) t += "  ·  " + contagem.vencendo + " vencendo"
        if (contagem.conferir) t += "  ·  " + contagem.conferir + " pra conferir"
        return t
    }
    corDestaque: contagem.vencido ? Tema.vencido : (contagem.vencendo ? Tema.vencendo : Tema.brilho)
    width: Math.min(900, parent ? parent.width * 0.92 : 900)
    height: Math.min(760, parent ? parent.height * 0.9 : 760)

    function abrirEm(novoLocal, idDestaque) {
        local = novoLocal
        destacarId = idDestaque || 0
        painelAbrir.visible = false
        ampliar.visible = false
        filtros.limpar()
        formulario.limpar()
        recarregar()
        open()
        formulario.focar()
        if (destacarId) timerDestaque.restart()
    }

    function recarregar() { dados = estoque.listar(local, filtros.filtro, filtros.busca) }

    Timer { id: timerDestaque; interval: 2600; onTriggered: m.destacarId = 0 }

    Connections {
        target: estoque
        function onDadosMudaram() { if (m.visible) m.recarregar() }
    }

    FotoAmpliada { id: ampliar; anchors.fill: parent; z: 50 }
    PainelAbrir { id: painelAbrir; anchors.fill: parent; z: 40 }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 14

        FormularioItem {
            id: formulario
            Layout.fillWidth: true
            local: m.local
        }

        BarraFiltros {
            id: filtros
            Layout.fillWidth: true
            contagem: m.contagem
            mostrarConferir: m.local === "botica"
            onFiltroChanged: if (m.visible) m.recarregar()
            onBuscaChanged: if (m.visible) m.recarregar()
        }

        ListView {
            id: lista
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 6
            model: m.dados.itens
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

            delegate: LinhaItem {
                required property var modelData
                width: ListView.view.width - 12
                item: modelData
                destacado: m.destacarId === modelData.id || formulario.editandoId === modelData.id
                onEditar: formulario.editar(modelData)
                onVerFoto: (url, legenda) => ampliar.mostrar(url, legenda, modelData.nome)
                onAbrir: painelAbrir.mostrar(modelData)
            }

            Text {
                anchors.centerIn: parent
                width: parent.width * 0.7
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                visible: lista.count === 0
                text: m.contagem.total === 0
                      ? "Nada guardado aqui ainda.\nComece pelo campo Nome lá em cima."
                      : "Nenhum item nesse filtro."
                color: Tema.textoFraco
                font.pixelSize: Tema.fonte + 1
            }
        }
    }
}
