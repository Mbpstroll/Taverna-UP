// Lista de receitas: busca, categorias, favoritas e os cartões
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: p
    property string tipo: "drink"
    property int categoria: 0
    property bool soFavoritas: false
    property var dados: ({ itens: [], contagem: { total: 0, favoritas: 0 } })
    property var categorias: []

    signal abrir(int receitaId)
    signal nova()
    signal importar()
    signal gerenciar()

    spacing: 14

    function reiniciar() {
        categoria = 0
        soFavoritas = false
        campoBusca.text = ""
        recarregar()
    }
    function recarregar() {
        categorias = receitas.categorias(tipo)
        if (categoria && !categorias.some(c => c.id === categoria)) categoria = 0   // foi apagada
        dados = receitas.listar(tipo, categoria, campoBusca.text, soFavoritas)
    }

    onVisibleChanged: if (visible) recarregar()
    onCategoriaChanged: recarregar()
    onSoFavoritasChanged: recarregar()
    Connections {
        target: receitas
        function onDadosMudaram() { if (p.visible) p.recarregar() }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Campo {
            id: campoBusca
            Layout.preferredWidth: 260
            placeholderText: "Buscar nome ou ingrediente…"
            onTextChanged: p.recarregar()
        }
        Item { Layout.fillWidth: true }
        Botao { texto: "Importar da internet"; tipo: "suave"; onClicked: p.importar() }
        Botao { texto: "Nova receita"; onClicked: p.nova() }
    }

    Flow {
        Layout.fillWidth: true
        spacing: 6
        Chip {
            texto: "Todas (" + p.dados.contagem.total + ")"
            ativo: p.categoria === 0 && !p.soFavoritas
            onClicked: { p.soFavoritas = false; p.categoria = 0 }
        }
        Repeater {
            model: p.categorias
            delegate: Chip {
                required property var modelData
                texto: modelData.nome + " (" + (p.dados.contagem[String(modelData.id)] || 0) + ")"
                ativo: p.categoria === modelData.id
                onClicked: { p.soFavoritas = false; p.categoria = modelData.id }
            }
        }
        Chip {
            texto: "★ Favoritas (" + p.dados.contagem.favoritas + ")"
            ativo: p.soFavoritas
            corAtiva: "#B07A00"
            onClicked: { p.categoria = 0; p.soFavoritas = !p.soFavoritas }
        }
        Chip {
            objectName: "chipGerenciarCategorias"
            texto: "✎ Categorias"
            onClicked: p.gerenciar()
        }
    }

    GridView {
        id: grade
        Layout.fillWidth: true
        Layout.fillHeight: true
        clip: true
        readonly property int colunas: Math.max(2, Math.floor(width / 200))
        cellWidth: Math.floor((width - 4) / colunas)
        cellHeight: cellWidth * 0.72 + 78
        model: p.dados.itens
        boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

        delegate: Item {
            required property var modelData
            width: grade.cellWidth
            height: grade.cellHeight
            CartaoReceita {
                anchors.fill: parent
                anchors.margins: 5
                receita: modelData
                onAbrir: p.abrir(modelData.id)
            }
        }

        Text {
            anchors.centerIn: parent
            width: parent.width * 0.7
            horizontalAlignment: Text.AlignHCenter
            wrapMode: Text.WordWrap
            visible: grade.count === 0
            text: p.dados.contagem.total === 0
                  ? "Nenhuma receita ainda.\nCrie uma em Nova receita ou traga da internet em Importar."
                  : "Nenhuma receita nesse filtro."
            color: Tema.textoFraco
            font.pixelSize: Tema.fonte + 1
        }
    }
}
