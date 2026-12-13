// Busca rápida (B-04): Ctrl+K em qualquer tela acha um item do estoque em qualquer local.
// ↑ ↓ escolhe, Enter abre o local filtrado pelo nome, com o item piscando. Esc fecha.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Popup {
    id: b
    property var resultados: []
    signal escolhido(string local, int itemId, string nome)

    parent: Overlay.overlay
    x: Math.round((parent.width - width) / 2)
    y: Math.round(parent.height * 0.12)
    width: Math.min(620, parent.width * 0.9)
    height: conteudo.implicitHeight + 24
    modal: true
    focus: true
    padding: 12
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    Overlay.modal: Rectangle { color: "#88000000" }

    function abrir() {
        campo.text = ""
        resultados = []
        lista.currentIndex = -1
        open()
        campo.forceActiveFocus()
    }
    function buscar() {
        resultados = estoque.buscaRapida(campo.text)
        lista.currentIndex = resultados.length ? 0 : -1
    }
    function escolher(i) {
        const r = resultados[i]
        if (!r) return
        close()
        escolhido(r.local, r.id, r.nome)
    }

    enter: Transition { NumberAnimation { property: "opacity"; from: 0; to: 1; duration: 110 } }
    exit: Transition { NumberAnimation { property: "opacity"; from: 1; to: 0; duration: 80 } }

    background: Rectangle {
        color: Tema.papel
        radius: Tema.raio + 4
        border.color: Tema.madeira
        border.width: 3
    }

    contentItem: ColumnLayout {
        id: conteudo
        spacing: 8

        Campo {
            id: campo
            objectName: "campoBuscaRapida"
            Layout.fillWidth: true
            implicitHeight: 44
            font.pixelSize: Tema.fonte + 2
            placeholderText: "Buscar no estoque: leite, arroz, dipirona…"
            onTextChanged: b.buscar()
            onAccepted: b.escolher(Math.max(0, lista.currentIndex))
            Keys.onDownPressed: lista.currentIndex = Math.min(lista.count - 1, lista.currentIndex + 1)
            Keys.onUpPressed: lista.currentIndex = Math.max(0, lista.currentIndex - 1)
        }

        Text {
            Layout.fillWidth: true
            Layout.leftMargin: 4
            visible: lista.count === 0
            text: campo.text.trim() === ""
                  ? "Procura na geladeira, na despensa e na botica.  ↑ ↓ escolhe  ·  Enter abre  ·  Esc fecha"
                  : "Nada com \"" + campo.text.trim() + "\" em casa."
            textFormat: Text.PlainText
            wrapMode: Text.WordWrap
            color: Tema.textoFraco
            font.pixelSize: Tema.fontePequena + 1
        }

        ListView {
            id: lista
            objectName: "listaBuscaRapida"
            Layout.fillWidth: true
            Layout.preferredHeight: Math.min(count, 7) * 54
            visible: count > 0
            clip: true
            model: b.resultados
            boundsBehavior: Flickable.StopAtBounds
            highlightMoveDuration: 0
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

            delegate: Rectangle {
                id: linha
                required property var modelData
                required property int index
                readonly property bool atual: ListView.isCurrentItem
                width: ListView.view.width
                height: 54
                radius: 8
                color: atual ? Tema.papelEscuro : (area.containsMouse ? "#F0E1C2" : "transparent")
                border.color: atual ? Tema.madeiraClara : "transparent"
                border.width: atual ? 2 : 0

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 10
                    anchors.rightMargin: 12
                    spacing: 10
                    MarcaItem { Layout.preferredWidth: 34; Layout.preferredHeight: 34; nome: linha.modelData.nome; foto: linha.modelData.foto }
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 1
                        Text {
                            Layout.fillWidth: true
                            text: linha.modelData.nome
                            textFormat: Text.PlainText
                            elide: Text.ElideRight
                            color: Tema.texto
                            font.pixelSize: Tema.fonte + 1
                            font.bold: true
                        }
                        Text {
                            Layout.fillWidth: true
                            text: linha.modelData.localNome + "  ·  " + formato.quantidade(linha.modelData.quantidade, linha.modelData.unidade)
                                  + (linha.modelData.principio ? "  ·  " + linha.modelData.principio : "")
                            textFormat: Text.PlainText
                            elide: Text.ElideRight
                            color: Tema.textoSuave
                            font.pixelSize: Tema.fontePequena + 1
                        }
                    }
                    Rectangle {
                        visible: linha.modelData.prazo !== ""
                        radius: 10
                        color: Tema.fundoStatus(linha.modelData.status)
                        implicitWidth: textoPrazo.implicitWidth + 16
                        implicitHeight: 22
                        Text {
                            id: textoPrazo
                            anchors.centerIn: parent
                            text: linha.modelData.prazo
                            color: Tema.textoStatus(linha.modelData.status)
                            font.pixelSize: Tema.fontePequena
                            font.bold: true
                        }
                    }
                }
                MouseArea {
                    id: area
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: b.escolher(linha.index)
                }
            }
        }
    }
}
