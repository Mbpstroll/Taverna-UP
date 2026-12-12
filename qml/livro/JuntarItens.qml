// Juntar dois itens: escolhe o outro item, qual nome fica e qual foto fica
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: j
    property var a: ({})          // item aberto (é o que fica)
    property var b: ({})          // o outro (sai)
    property int nomeDe: 0
    property int fotoDe: 0
    property var resultados: []

    signal voltar()
    signal juntado(int itemId)

    spacing: 14

    function comecar(itemA, idB) {
        a = itemA
        b = idB ? itens.obter(idB) : ({})
        nomeDe = a.id
        fotoDe = a.foto ? a.id : (b.id && b.foto ? b.id : a.id)
        campoBusca.text = ""
        resultados = []
    }
    function escolher(id) {
        b = itens.obter(id)
        if (!a.foto && b.foto) fotoDe = b.id
    }

    RowLayout {
        Layout.fillWidth: true
        Botao { texto: "← Cancelar"; tipo: "fantasma"; onClicked: j.voltar() }
        Text { text: "Juntar \"" + (j.a.nome || "") + "\" com outro item"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true; textFormat: Text.PlainText }
        Item { Layout.fillWidth: true }
    }

    // ---------- escolher o outro item ----------
    ColumnLayout {
        visible: !j.b.id
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 8
        Campo {
            id: campoBusca
            Layout.fillWidth: true
            placeholderText: "Buscar o outro item…"
            onTextChanged: j.resultados = text.trim() === "" ? [] : itens.listar("todos", text, "").itens.filter(i => i.id !== j.a.id).slice(0, 12)
        }
        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 4
            model: j.resultados
            delegate: Rectangle {
                required property var modelData
                width: ListView.view.width
                height: 48
                radius: 8
                color: m.containsMouse ? Tema.papelEscuro : "#FFF8EA"
                border.color: Tema.papelLinha
                RowLayout {
                    anchors.fill: parent
                    anchors.margins: 6
                    spacing: 10
                    MarcaItem { Layout.preferredWidth: 36; Layout.preferredHeight: 36; nome: modelData.nome; foto: modelData.foto }
                    Text { text: modelData.nome; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fonte; Layout.fillWidth: true }
                }
                MouseArea { id: m; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: j.escolher(modelData.id) }
            }
        }
    }

    // ---------- escolher nome e foto ----------
    ColumnLayout {
        visible: !!j.b.id
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 14

        Text {
            Layout.fillWidth: true
            wrapMode: Text.WordWrap
            textFormat: Text.PlainText
            text: "Tudo que usa \"" + (j.b.nome || "") + "\" (estoque e receitas) passa a usar o item que fica. O nome que sair vira um dos outros nomes do item."
            color: Tema.textoSuave
            font.pixelSize: Tema.fonte
        }

        Rotulo { texto: "Nome que fica" }
        RowLayout {
            spacing: 6
            Chip { texto: j.a.nome || ""; ativo: j.nomeDe === j.a.id; onClicked: j.nomeDe = j.a.id }
            Chip { texto: j.b.nome || ""; ativo: j.nomeDe === j.b.id; onClicked: j.nomeDe = j.b.id }
        }

        Rotulo { texto: "Foto que fica" }
        RowLayout {
            spacing: 14
            Repeater {
                model: [j.a, j.b]
                delegate: Rectangle {
                    required property var modelData
                    width: 120
                    height: 132
                    radius: 10
                    color: "#FFF8EA"
                    border.color: j.fotoDe === modelData.id ? Tema.madeira : Tema.papelLinha
                    border.width: j.fotoDe === modelData.id ? 3 : 1
                    Column {
                        anchors.centerIn: parent
                        spacing: 6
                        MarcaItem { width: 80; height: 80; anchors.horizontalCenter: parent.horizontalCenter; nome: modelData.nome || ""; foto: modelData.foto || "" }
                        Text { anchors.horizontalCenter: parent.horizontalCenter; text: modelData.foto ? "esta foto" : "sem foto"; color: Tema.textoSuave; font.pixelSize: Tema.fontePequena }
                    }
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: j.fotoDe = modelData.id }
                }
            }
        }

        Item { Layout.fillHeight: true }
        RowLayout {
            Layout.fillWidth: true
            Botao { texto: "Escolher outro item"; tipo: "fantasma"; onClicked: j.b = ({}) }
            Item { Layout.fillWidth: true }
            Botao {
                texto: "Juntar"
                onClicked: { if (itens.juntar(j.a.id, j.b.id, j.nomeDe, j.fotoDe)) j.juntado(j.a.id) }
            }
        }
    }
}
