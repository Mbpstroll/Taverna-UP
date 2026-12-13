// Uma lista aberta (ou do histórico, só pra ver): pôr item, Retirar, ✓ Comprei, riscados com Desfazer.
// O último Comprei leva a lista pro histórico e mostra "Lista concluída · Desfazer" por alguns segundos.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: dl
    property int listaId: 0
    property var dados: ({ lista: {}, pendentes: [], comprados: [] })
    property var outrasListas: []
    property string mensagem: ""
    property bool mensagemErro: false
    property int desfazerLinha: 0       // "Lista concluída · Desfazer"
    property bool renomeando: false
    property bool confirmandoApagar: false
    signal voltar(string aviso)
    signal abrirOutra(int id)

    readonly property bool somenteVer: dados.lista.concluida === true && desfazerLinha === 0
    spacing: 8

    function recarregar() {
        if (!listaId) return
        const d = listas.itens(listaId)
        if (!d.lista) { voltar(""); return }
        dados = d
        outrasListas = listas.abertas().filter(l => !l.fixa)
    }
    onListaIdChanged: { mensagem = ""; desfazerLinha = 0; renomeando = false; confirmandoApagar = false; recarregar() }
    Connections {
        target: listas
        function onDadosMudaram() { if (dl.visible) dl.recarregar() }
        function onErro(texto) { if (dl.visible) dl.avisar(texto, true) }
    }
    Timer { id: timerMensagem; interval: 6000; onTriggered: { dl.mensagem = ""; dl.desfazerLinha = 0 } }
    function avisar(texto, erro) { mensagem = texto; mensagemErro = erro; timerMensagem.restart() }

    // As linhas somem da lista no meio do clique, então tudo roda aqui, com uma cópia do item
    function comprar(item) {
        const i = Object.assign({}, item)
        if (i.automatico) {
            listas.compreiAutomatico(i.itemId)
            avisar(i.nome + " foi pra " + i.localNome + ". Falta a validade.", false)
            return
        }
        const r = listas.comprei(i.linhaId)
        if (r === "erro") return
        if (r === "concluida") {
            avisar("Lista concluída! Foi pro histórico.", false)
            desfazerLinha = i.linhaId
        } else avisar(i.nome + " foi pra " + i.localNome + ". Falta a validade.", false)
    }
    function retirar(item) {
        const r = listas.retirar(item.linhaId)
        if (r === "apagada") voltar("\"" + dados.lista.nome + "\" foi apagada: tudo foi retirado e nada comprado.")
        else if (r === "concluida") avisar("Lista concluída! Foi pro histórico.", false)
    }
    function desfazer(linhaId) {
        const texto = listas.desfazer(linhaId)
        desfazerLinha = 0
        if (texto) avisar(texto, false)
    }
    function porNaLista() {
        if (campoNome.aceitarSeMarcada()) return
        if (!campoNome.text.trim()) { campoNome.forceActiveFocus(); return }
        const nome = campoNome.text.trim()
        if (listas.adicionar(listaId, campoNome.text, campoQtd.text, campoQtd.text.trim() ? seletorUnidade.currentText : "")) {
            avisar(nome + " na lista.", false)
            campoNome.text = ""
            campoQtd.text = ""
            campoNome.forceActiveFocus()
        }
    }

    // ---------- cabeçalho ----------
    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { objectName: "voltarListas"; texto: "← Listas"; tipo: "fantasma"; compacto: true; onClicked: dl.voltar("") }
        Text {
            visible: !dl.renomeando
            text: dl.dados.lista.nome || ""
            textFormat: Text.PlainText
            color: Tema.texto
            font.pixelSize: Tema.fonteTitulo
            font.bold: true
            elide: Text.ElideRight
            Layout.fillWidth: true
        }
        Campo {
            id: campoRenomear
            visible: dl.renomeando
            Layout.fillWidth: true
            onAccepted: if (listas.renomear(dl.listaId, text)) dl.renomeando = false
        }
        Text {
            visible: dl.dados.lista.concluida === true
            text: "concluída em " + (dl.dados.lista.concluidaEm || "")
            color: Tema.textoFraco
            font.pixelSize: Tema.fontePequena + 1
        }
        Botao {
            visible: !dl.dados.lista.fixa && !dl.dados.lista.concluida
            texto: dl.renomeando ? "Salvar nome" : "Renomear"
            tipo: "fantasma"
            compacto: true
            onClicked: {
                if (!dl.renomeando) { campoRenomear.text = dl.dados.lista.nome; dl.renomeando = true; campoRenomear.forceActiveFocus() }
                else if (listas.renomear(dl.listaId, campoRenomear.text)) dl.renomeando = false
            }
        }
        Botao {
            visible: dl.dados.lista.concluida === true
            texto: "Usar de novo"
            tipo: "suave"
            compacto: true
            onClicked: { const nova = listas.usarDeNovo(dl.listaId); if (nova) dl.abrirOutra(nova) }
        }
        Botao {
            objectName: "apagarLista"
            visible: !dl.dados.lista.fixa
            texto: dl.confirmandoApagar ? "Certeza?" : "Apagar lista"
            tipo: dl.confirmandoApagar ? "perigo" : "fantasma"
            compacto: true
            onClicked: {
                if (!dl.confirmandoApagar) { dl.confirmandoApagar = true; timerApagar.restart(); return }
                const nome = dl.dados.lista.nome
                if (listas.apagar(dl.listaId)) dl.voltar("\"" + nome + "\" apagada.")
            }
            Timer { id: timerApagar; interval: 3000; onTriggered: dl.confirmandoApagar = false }
        }
    }

    // ---------- pôr item ----------
    RowLayout {
        Layout.fillWidth: true
        visible: !dl.dados.lista.concluida
        spacing: 6
        CampoItem {
            id: campoNome
            objectName: "campoItemLista"
            Layout.fillWidth: true
            placeholderText: "Pôr na lista: ex. carvão, cerveja, guardanapo…"
            onAccepted: dl.porNaLista()
            onEscolhida: s => seletorUnidade.currentIndex = Math.max(0, estoque.unidades.indexOf(s.unidade))
            EtiquetaNovo {
                visible: campoNome.novo
                anchors.right: parent.right
                anchors.rightMargin: 8
                anchors.verticalCenter: parent.verticalCenter
            }
        }
        Campo {
            id: campoQtd
            Layout.preferredWidth: 64
            placeholderText: "Qtd."
            horizontalAlignment: Text.AlignHCenter
            validator: RegularExpressionValidator { regularExpression: /^[0-9]{0,4}([.,][0-9]{0,2})?$/ }
            onAccepted: dl.porNaLista()
        }
        Seletor { id: seletorUnidade; Layout.preferredWidth: 104; model: estoque.unidades; enabled: campoQtd.text.trim() !== "" }
        Botao { objectName: "botaoPorNaListaSalva"; texto: "+ Pôr na lista"; tipo: "suave"; onClicked: dl.porNaLista() }
    }

    // ---------- aviso (e o "Desfazer" da lista concluída) ----------
    Rectangle {
        Layout.fillWidth: true
        visible: dl.mensagem !== ""
        implicitHeight: 40
        radius: 8
        color: dl.mensagemErro ? Tema.vencidoFundo : Tema.okFundo
        RowLayout {
            anchors.fill: parent
            anchors.leftMargin: 12
            anchors.rightMargin: 6
            Text {
                objectName: "avisoLista"
                Layout.fillWidth: true
                text: dl.mensagem
                textFormat: Text.PlainText
                elide: Text.ElideRight
                color: dl.mensagemErro ? Tema.vencidoTexto : Tema.okTexto
                font.pixelSize: Tema.fonte
                font.bold: true
            }
            Botao {
                objectName: "desfazerConclusao"
                visible: dl.desfazerLinha > 0
                texto: "Desfazer"
                tipo: "suave"
                compacto: true
                onClicked: dl.desfazer(dl.desfazerLinha)
            }
        }
    }
    Text {
        visible: dl.dados.lista.fixa === true && dl.mensagem === ""
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: "Itens marcados como \"sempre ter em casa\" no livro de registros entram aqui sozinhos e saem quando você repõe."
        color: Tema.textoFraco
        font.pixelSize: Tema.fontePequena
    }

    // ---------- itens ----------
    ScrollView {
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        contentWidth: availableWidth
        ColumnLayout {
            width: parent.width
            spacing: 6
            Text {
                visible: dl.dados.pendentes.length === 0 && !dl.dados.lista.concluida
                text: dl.dados.lista.fixa ? "Nada faltando em casa." : "Lista vazia. Ponha os itens acima."
                color: Tema.textoFraco
                font.pixelSize: Tema.fonte
                Layout.leftMargin: 4
            }
            Repeater {
                model: dl.dados.pendentes
                delegate: LinhaLista {
                    required property var modelData
                    Layout.fillWidth: true
                    item: modelData
                    fixa: dl.dados.lista.fixa === true
                    outrasListas: dl.outrasListas
                    onComprei: dl.comprar(modelData)
                    onRetirar: dl.retirar(modelData)
                    onMandar: id => { if (listas.mandarPraLista(id, modelData.itemId, modelData.quantidade || 0, modelData.unidade || ""))
                                          dl.avisar(modelData.nome + " mandado pra outra lista.", false) }
                }
            }
            Text {
                visible: dl.dados.comprados.length > 0
                text: "Comprados (" + dl.dados.comprados.length + ")"
                color: Tema.textoSuave
                font.pixelSize: Tema.fonte
                font.bold: true
                Layout.topMargin: 8
            }
            Repeater {
                model: dl.dados.comprados
                delegate: LinhaLista {
                    required property var modelData
                    Layout.fillWidth: true
                    item: modelData
                    somenteVer: dl.somenteVer
                    onDesfazer: dl.desfazer(modelData.linhaId)
                }
            }
        }
    }
}
