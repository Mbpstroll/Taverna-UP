// Lista do livro de registros: busca, filtros e os itens
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: p
    property string filtro: "todos"     // todos | sem_foto | sem_uso
    property string local: ""
    property var dados: ({ itens: [], contagem: { total: 0, sem_foto: 0, sem_uso: 0 } })

    signal abrir(int itemId)

    spacing: 12

    function reiniciar() { filtro = "todos"; local = ""; campoBusca.text = ""; recarregar() }
    function recarregar() { dados = itens.listar(filtro, campoBusca.text, local) }

    onVisibleChanged: if (visible) recarregar()
    onFiltroChanged: recarregar()
    onLocalChanged: recarregar()
    Connections {
        target: itens
        function onDadosMudaram() { if (p.visible) p.recarregar() }
    }

    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: "Todos os itens do app num lugar só. Mudar o nome ou a foto aqui muda no estoque e nas receitas."
        color: Tema.textoSuave
        font.pixelSize: Tema.fontePequena + 1
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 6
        Campo {
            id: campoBusca
            Layout.preferredWidth: 240
            placeholderText: "Buscar item…"
            onTextChanged: p.recarregar()
        }
        Item { Layout.preferredWidth: 6 }
        Chip { texto: "Todos (" + p.dados.contagem.total + ")"; ativo: p.filtro === "todos"; onClicked: p.filtro = "todos" }
        Chip { texto: "Sem foto (" + p.dados.contagem.sem_foto + ")"; ativo: p.filtro === "sem_foto"; onClicked: p.filtro = "sem_foto" }
        Chip { texto: "Sem uso (" + p.dados.contagem.sem_uso + ")"; ativo: p.filtro === "sem_uso"; onClicked: p.filtro = "sem_uso" }
        Item { Layout.fillWidth: true }
    }
    Flow {
        Layout.fillWidth: true
        spacing: 6
        Repeater {
            model: Object.keys(itens.locais)
            delegate: Chip {
                required property string modelData
                texto: itens.locais[modelData]
                ativo: p.local === modelData
                corAtiva: Tema.madeiraClara
                onClicked: p.local = (p.local === modelData ? "" : modelData)
            }
        }
    }

    GridView {
        id: grade
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        readonly property int colunas: Math.max(3, Math.floor(width / 150))
        cellWidth: Math.floor((width - 4) / colunas)
        cellHeight: 156
        model: p.dados.itens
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
                onAbrir: p.abrir(modelData.id)
            }
        }
        Text {
            anchors.centerIn: parent
            visible: grade.count === 0
            text: p.dados.contagem.total === 0 ? "Nenhum item ainda." : "Nenhum item nesse filtro."
            color: Tema.textoFraco
            font.pixelSize: Tema.fonte + 1
        }
    }
}
