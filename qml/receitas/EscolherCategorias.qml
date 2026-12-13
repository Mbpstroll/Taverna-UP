// Até 3 categorias da receita (B-27), com "+ Nova categoria" na hora
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: ec
    objectName: "escolherCategorias"
    property string tipo: "drink"
    property var selecionadas: []      // ids, na ordem em que foram marcadas
    property var lista: []
    property bool criando: false
    readonly property int maximo: receitas.maxCategorias

    spacing: 6

    function recarregar() { lista = receitas.categorias(tipo) }
    function padrao() { recarregar(); selecionadas = lista.length ? [lista[0].id] : [] }
    function definir(ids) { recarregar(); selecionadas = Array.from(ids || []) }
    function alternar(id) {
        const n = selecionadas.slice()
        const i = n.indexOf(id)
        if (i >= 0) {
            if (n.length > 1) n.splice(i, 1)     // pelo menos uma
        } else if (n.length < maximo) {
            n.push(id)
        }
        selecionadas = n
    }
    function criar() {
        const id = receitas.criarCategoria(tipo, campoNova.text)
        if (!id) return
        campoNova.text = ""
        criando = false
        recarregar()
        if (selecionadas.length < maximo) selecionadas = selecionadas.concat([id])
    }

    onTipoChanged: recarregar()
    Component.onCompleted: recarregar()

    Flow {
        Layout.fillWidth: true
        spacing: 6
        Repeater {
            model: ec.lista
            delegate: Chip {
                required property var modelData
                readonly property bool marcada: ec.selecionadas.indexOf(modelData.id) >= 0
                texto: (marcada ? "✓ " : "") + modelData.nome
                ativo: marcada
                enabled: marcada || ec.selecionadas.length < ec.maximo
                opacity: enabled ? 1 : 0.45
                onClicked: ec.alternar(modelData.id)
            }
        }
        Chip {
            objectName: "chipNovaCategoria"
            texto: "+ Nova categoria"
            visible: !ec.criando
            onClicked: { ec.criando = true; campoNova.forceActiveFocus() }
        }
    }
    RowLayout {
        visible: ec.criando
        spacing: 6
        Campo {
            id: campoNova
            objectName: "campoNovaCategoria"
            Layout.preferredWidth: 220
            placeholderText: "Nome da categoria"
            maximumLength: 30
            onAccepted: ec.criar()
        }
        Botao { texto: "Criar"; compacto: true; enabled: campoNova.text.trim() !== ""; onClicked: ec.criar() }
        Botao { texto: "Cancelar"; tipo: "fantasma"; compacto: true; onClicked: { campoNova.text = ""; ec.criando = false } }
    }
    Text {
        text: "Escolha até " + ec.maximo + "."
        color: Tema.textoFraco
        font.pixelSize: Tema.fontePequena
    }
}
