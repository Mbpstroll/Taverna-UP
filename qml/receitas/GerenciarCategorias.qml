// Categorias das receitas (B-27): criar, renomear e apagar
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: g
    objectName: "gerenciarCategorias"
    property string tipo: "drink"
    property var lista: []
    property int apagando: 0
    property string mensagem: ""
    signal voltar()

    spacing: 14

    function recarregar() { lista = receitas.categorias(tipo) }
    function criar() {
        if (receitas.criarCategoria(tipo, campoNova.text)) {
            campoNova.text = ""
            mensagem = ""
        }
    }

    onVisibleChanged: if (visible) { apagando = 0; mensagem = ""; campoNova.text = ""; recarregar() }
    Connections {
        target: receitas
        function onDadosMudaram() { if (g.visible) { g.apagando = 0; g.mensagem = ""; g.recarregar() } }
        function onErro(texto) { if (g.visible) g.mensagem = texto }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Voltar"; tipo: "fantasma"; onClicked: g.voltar() }
        Text {
            text: "Categorias de " + (g.tipo === "drink" ? "drinks" : "comidas")
            color: Tema.texto
            font.pixelSize: Tema.fonte + 2
            font.bold: true
        }
        Item { Layout.fillWidth: true }
        Text { text: g.mensagem; visible: g.mensagem !== ""; color: Tema.vencidoTexto; font.pixelSize: Tema.fonte; font.bold: true }
    }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: "Cada receita pode ter até " + receitas.maxCategorias + " categorias. As que vêm com o app podem ser renomeadas; as que você criou também podem ser apagadas."
        color: Tema.textoSuave
        font.pixelSize: Tema.fonte
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Campo {
            id: campoNova
            objectName: "campoCriarCategoria"
            Layout.preferredWidth: 260
            placeholderText: "Nova categoria (ex: Tropicais)"
            maximumLength: 30
            onAccepted: g.criar()
        }
        Botao { texto: "+ Criar"; enabled: campoNova.text.trim() !== ""; onClicked: g.criar() }
    }

    ScrollView {
        Layout.fillWidth: true
        Layout.fillHeight: true
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 8
            Repeater {
                model: g.lista
                delegate: LinhaCategoria {
                    required property var modelData
                    Layout.fillWidth: true
                    categoria: modelData
                    outras: g.lista.filter(c => c.id !== modelData.id)
                    apagando: g.apagando === modelData.id
                    onPedirApagar: g.apagando = modelData.id
                    onCancelarApagar: g.apagando = 0
                }
            }
        }
    }
}
