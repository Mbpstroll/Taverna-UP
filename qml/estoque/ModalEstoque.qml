// Modal de estoque: usado pela geladeira mágica, despensa e botica
import QtCore
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"
import "../alforjes"

Modal {
    id: m

    property string local: "geladeira"
    property int destacarId: 0
    readonly property string textoVazio: campoSintoma.text && local === "botica"
        ? "Nenhum remédio em casa marcado pra \"" + campoSintoma.text + "\"."
        : contagem.total === 0
          ? "Nada guardado aqui ainda.\nClique em \"+ Guardar item novo\" lá em cima."
          : "Nenhum item nesse filtro."
    property bool formAberto: false   // "Guardar item novo" começa recolhido: o foco é a lista
    property string aviso: ""
    property string aba: "armario"
    // lista | blocos, uma pra cada local (geladeira, despensa e botica); começa em blocos e fica guardada
    property var visoes: ({ geladeira: "blocos", despensa: "blocos", botica: "blocos" })
    readonly property string visao: visoes[local] || "blocos"
    function mudarVisao(nova) {
        const v = Object.assign({}, visoes)
        v[local] = nova
        visoes = v
        ajustes.visoesTexto = JSON.stringify(v)
    }

    Settings {
        id: ajustes
        category: "estoque"
        property string visoesTexto: ""
    }
    Component.onCompleted: {
        try { if (ajustes.visoesTexto) visoes = Object.assign({}, visoes, JSON.parse(ajustes.visoesTexto)) } catch (e) {}
    }   // botica: armario | alforjes (B-21)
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

    // "alforje" vem do quadro de avisos: abre a botica direto no alforje (idDestaque = id do alforje)
    function abrirEm(novoLocal, idDestaque) {
        if (novoLocal === "alforje") {
            abrirEm("botica", 0)
            aba = "alforjes"
            painelAlforjes.abrirKit(idDestaque)
            return
        }
        local = novoLocal
        destacarId = idDestaque || 0
        aba = "armario"
        painelAlforjes.kitAberto = 0
        painelAbrir.visible = false
        ampliar.visible = false
        filtros.limpar()
        campoSintoma.text = ""
        formulario.limpar()
        formAberto = false
        aviso = ""
        recarregar()
        open()
        if (destacarId) {
            timerDestaque.restart()
            Qt.callLater(mostrarDestacado)
        }
    }

    // B-04: busca rápida abre o local já filtrado pelo nome, com o item piscando
    function abrirBuscado(novoLocal, idDestaque, nome) {
        abrirEm(novoLocal, idDestaque)
        filtros.busca = nome
        recarregar()
        Qt.callLater(mostrarDestacado)
    }

    // rola até o item destacado (vindo do quadro ou da busca rápida, B-04)
    function mostrarDestacado() {
        const i = dados.itens.findIndex(x => x.id === destacarId)
        if (i < 0) return
        lista.positionViewAtIndex(i, ListView.Center)
        grade.positionViewAtIndex(i, GridView.Center)
    }

    // B-02: "Guardar" na lista de compras abre o local com o cadastro já preenchido
    function guardarNovo(novoLocal, nome, quantidade, unidade) {
        abrirEm(novoLocal, 0)
        formAberto = true
        Qt.callLater(() => formulario.preencher(nome, quantidade, unidade))
    }

    function abrirFormulario() {
        formulario.limpar()
        formAberto = true
        Qt.callLater(formulario.focar)
    }

    Timer { id: timerAviso; interval: 3500; onTriggered: m.aviso = "" }

    function recarregar() { dados = estoque.listar(local, filtros.filtro, filtros.busca, local === "botica" ? campoSintoma.text : "") }

    Timer { id: timerDestaque; interval: 2600; onTriggered: m.destacarId = 0 }

    Connections {
        target: estoque
        function onDadosMudaram() {
            if (!m.visible) return
            m.recarregar()
            if (formulario.editandoId)
                for (const i of m.dados.itens) formulario.quantidadeMudou(i)
        }
    }

    FotoAmpliada { id: ampliar; anchors.fill: parent; z: 50 }
    PainelAbrir { id: painelAbrir; anchors.fill: parent; z: 40 }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 14

        RowLayout {
            Layout.fillWidth: true
            visible: m.local === "botica"
            spacing: 6
            Chip { visible: m.local === "botica"; texto: "Armário"; ativo: m.aba === "armario"; onClicked: m.aba = "armario" }
            Chip {
                visible: m.local === "botica"
                texto: "Alforjes"
                ativo: m.aba === "alforjes"
                onClicked: { m.aba = "alforjes"; painelAlforjes.kitAberto = 0; painelAlforjes.recarregar() }
            }
            Item { Layout.fillWidth: true }
            Text {
                visible: m.aviso !== "" && !m.formAberto
                text: m.aviso
                textFormat: Text.PlainText
                color: Tema.okTexto
                font.pixelSize: Tema.fonte
                font.bold: true
            }
            Botao {
                objectName: "botaoGuardarNovoBotica"
                visible: m.aba === "armario" && !m.formAberto
                texto: "+ Guardar item novo"
                onClicked: m.abrirFormulario()
            }
        }

        PainelAlforjes {
            id: painelAlforjes
            Layout.fillWidth: true
            Layout.fillHeight: true
            visible: m.aba === "alforjes"
        }

        FormularioItem {
            id: formulario
            visible: m.aba === "armario" && m.formAberto
            Layout.fillWidth: true
            local: m.local
            onRecolher: m.formAberto = false
            onSalvo: (texto, edicao) => {
                if (!edicao) return  // item novo: continua aberto pra guardar o próximo
                m.formAberto = false
                m.aviso = texto
                timerAviso.restart()
            }
        }

        // busca, filtros e o botão de cadastro na mesma linha
        RowLayout {
            Layout.fillWidth: true
            visible: m.aba === "armario"
            spacing: 8
            BarraFiltros {
                id: filtros
                visible: m.aba === "armario"
                Layout.fillWidth: true
                contagem: m.contagem
                mostrarConferir: m.local === "botica"
                onFiltroChanged: if (m.visible) m.recarregar()
                onBuscaChanged: if (m.visible) m.recarregar()
            }
            Chip {
                objectName: "visaoLista"; texto: "☰"; ativo: m.visao === "lista"; onClicked: m.mudarVisao("lista")
                ToolTip.visible: hovered; ToolTip.text: "Ver em lista"; ToolTip.delay: 400
            }
            Chip {
                objectName: "visaoBlocos"; texto: "▦"; ativo: m.visao === "blocos"; onClicked: m.mudarVisao("blocos")
                ToolTip.visible: hovered; ToolTip.text: "Ver em blocos"; ToolTip.delay: 400
            }
            Text {
                visible: m.aviso !== "" && !m.formAberto && m.local !== "botica"
                text: m.aviso
                textFormat: Text.PlainText
                color: Tema.okTexto
                font.pixelSize: Tema.fonte
                font.bold: true
            }
            Botao {
                objectName: "botaoGuardarNovo"
                visible: !m.formAberto && m.local !== "botica"  // na botica ele fica na linha das abas
                texto: "+ Guardar item novo"
                onClicked: m.abrirFormulario()
            }
        }

        // botica: busca por sintoma pelas etiquetas "pra que serve" (B-18)
        RowLayout {
            Layout.fillWidth: true
            visible: m.local === "botica" && m.aba === "armario"
            spacing: 10
            Campo {
                id: campoSintoma
                objectName: "campoSintoma"
                Layout.preferredWidth: 300
                placeholderText: "O que você está sentindo?"
                onTextChanged: if (m.visible) m.recarregar()
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                text: campoSintoma.text
                      ? "Remédios em casa que você marcou pra isso. Só um lembrete seu, não é orientação médica."
                      : "Filtra pelo \"pra que serve\" que você escreveu em cada remédio. Só um lembrete seu, não é orientação médica."
                color: Tema.textoFraco
                font.pixelSize: Tema.fontePequena
            }
        }

        ListView {
            id: lista
            visible: m.aba === "armario" && m.visao === "lista"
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
                mostrarEtiquetas: campoSintoma.text !== ""
                destacado: m.destacarId === modelData.id || formulario.editandoId === modelData.id
                piscar: m.destacarId === modelData.id
                onEditar: { m.formAberto = true; formulario.editar(modelData) }
                onVerFoto: (url, legenda) => ampliar.mostrar(url, legenda, modelData.nome)
                onAbrir: painelAbrir.mostrar(modelData)
            }

            Text {
                anchors.centerIn: parent
                width: parent.width * 0.7
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                visible: lista.count === 0
                textFormat: Text.PlainText
                text: m.textoVazio
                color: Tema.textoFraco
                font.pixelSize: Tema.fonte + 1
            }
        }

        // visão em blocos, como os cartões de drinks e comidas
        GridView {
            id: grade
            objectName: "gradeEstoque"
            visible: m.aba === "armario" && m.visao === "blocos"
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            readonly property int colunas: Math.max(2, Math.floor(width / 210))
            cellWidth: Math.floor((width - 12) / colunas)
            cellHeight: m.local === "botica" ? 300 : 266
            model: m.dados.itens
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

            delegate: Item {
                required property var modelData
                width: grade.cellWidth
                height: grade.cellHeight
                CartaoItem {
                    anchors.fill: parent
                    anchors.margins: 5
                    item: modelData
                    destacado: m.destacarId === modelData.id || formulario.editandoId === modelData.id
                    piscar: m.destacarId === modelData.id
                    onEditar: { m.formAberto = true; formulario.editar(modelData) }
                    onVerFoto: (url, legenda) => ampliar.mostrar(url, legenda, modelData.nome)
                    onAbrir: painelAbrir.mostrar(modelData)
                }
            }

            Text {
                anchors.centerIn: parent
                width: parent.width * 0.7
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                visible: grade.count === 0
                textFormat: Text.PlainText
                text: m.textoVazio
                color: Tema.textoFraco
                font.pixelSize: Tema.fonte + 1
            }
        }
    }
}
