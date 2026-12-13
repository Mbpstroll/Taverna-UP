// Lista de compras simples no quadro de avisos (B-02).
// Os itens com "sempre ter em casa" entram sozinhos; dá pra pôr outros à mão.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: lc
    property var linhas: []
    property string mensagem: ""
    property bool mensagemErro: false
    signal guardar(string local, string nome, real quantidade, string unidade)

    spacing: 6

    function adicionar() {
        if (campoNome.aceitarSeMarcada()) return
        if (!campoNome.text.trim()) { campoNome.forceActiveFocus(); return }
        const nome = campoNome.text.trim()
        if (compras.adicionar(campoNome.text, campoQtd.text, campoQtd.text.trim() ? seletorUnidade.currentText : "")) {
            avisar(nome + " na lista.", false)
            campoNome.text = ""
            campoQtd.text = ""
            campoNome.forceActiveFocus()
        }
    }
    function avisar(texto, erro) { mensagem = texto; mensagemErro = erro; timerMensagem.restart() }
    Timer { id: timerMensagem; interval: 3200; onTriggered: lc.mensagem = "" }
    Connections {
        target: compras
        function onErro(texto) { if (lc.visible) lc.avisar(texto, true) }
    }

    RowLayout {
        spacing: 8
        Rectangle { width: 12; height: 12; radius: 6; color: Tema.madeiraClara }
        Text { text: "Lista de compras"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
        Text {
            visible: lc.linhas.length > 0
            text: lc.linhas.length + (lc.linhas.length === 1 ? " item" : " itens")
            color: Tema.textoFraco
            font.pixelSize: Tema.fonte
        }
    }

    // pôr à mão
    RowLayout {
        Layout.fillWidth: true
        spacing: 6
        CampoItem {
            id: campoNome
            objectName: "campoCompra"
            Layout.fillWidth: true
            placeholderText: "Pôr na lista: ex. fermento, sabão…"
            onAccepted: lc.adicionar()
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
            onAccepted: lc.adicionar()
        }
        Seletor { id: seletorUnidade; Layout.preferredWidth: 104; model: estoque.unidades; enabled: campoQtd.text.trim() !== "" }
        Botao { objectName: "botaoPorNaLista"; texto: "+ Pôr na lista"; tipo: "suave"; onClicked: lc.adicionar() }
    }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: lc.mensagem !== "" ? lc.mensagem
              : "Itens marcados como \"sempre ter em casa\" no livro de registros entram sozinhos quando ficam abaixo do mínimo."
        textFormat: Text.PlainText
        color: lc.mensagem === "" ? Tema.textoFraco : (lc.mensagemErro ? Tema.vencidoTexto : Tema.okTexto)
        font.pixelSize: Tema.fontePequena
        font.bold: lc.mensagem !== ""
    }

    Text {
        visible: lc.linhas.length === 0
        text: "Nada pra comprar."
        color: Tema.textoFraco
        font.pixelSize: Tema.fonte
        Layout.leftMargin: 20
    }
    Repeater {
        model: lc.linhas
        delegate: LinhaCompra {
            required property var modelData
            Layout.fillWidth: true
            item: modelData
            onGuardar: lc.guardar(modelData.local, modelData.nome, modelData.quantidade || 1, modelData.unidade || "")
        }
    }
}
