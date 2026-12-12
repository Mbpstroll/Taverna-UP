// Campo de nome de item com autocompletar da lista central (livro de registros).
// `novo` fica true quando o nome ainda não existe na lista.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."

Campo {
    id: campo

    property string local: ""
    readonly property bool listaAberta: sugestoes.opened
    property bool novo: false

    signal escolhida(var sugestao)     // escolheu uma sugestão da lista
    signal reconhecido(var sugestao)   // digitou um nome que já existe

    placeholderText: "Ex: leite, arroz, dipirona…"

    function fechar() { sugestoes.close() }

    // Enter com a lista aberta e um item marcado: usa a sugestão em vez de guardar
    function aceitarSeMarcada() {
        if (sugestoes.opened && lista.currentIndex >= 0) {
            usar(lista.currentIndex)
            return true
        }
        return false
    }

    function usar(i) {
        const s = lista.model[i]
        if (!s) return
        text = s.nome
        sugestoes.close()
        escolhida(s)
    }

    onTextChanged: novo = itens.itemNovo(text)
    onTextEdited: {
        const s = itens.sugestoes(text, local)
        const alvo = text.trim().toLowerCase()
        const igual = s.find(x => x.nome.toLowerCase() === alvo)
        if (igual) reconhecido(igual)
        lista.model = s
        lista.currentIndex = -1
        if (s.length && !(igual && s.length === 1) && alvo.length > 0) sugestoes.open()
        else sugestoes.close()
    }

    // saiu do campo (ex: clicou na validade): fecha a lista
    onActiveFocusChanged: if (!activeFocus) fecharDepois.restart()
    Timer { id: fecharDepois; interval: 150; onTriggered: if (!campo.activeFocus) sugestoes.close() }

    Keys.onDownPressed: if (sugestoes.opened) lista.currentIndex = Math.min(lista.count - 1, lista.currentIndex + 1)
    Keys.onUpPressed: if (sugestoes.opened) lista.currentIndex = Math.max(-1, lista.currentIndex - 1)
    Keys.onEscapePressed: event => {
        if (sugestoes.opened) { sugestoes.close(); event.accepted = true }
        else event.accepted = false
    }
    Keys.onTabPressed: event => {
        if (sugestoes.opened && lista.count > 0) {
            usar(Math.max(0, lista.currentIndex))
            event.accepted = true
        } else event.accepted = false
    }

    Popup {
        id: sugestoes
        y: campo.height + 2
        width: campo.width
        padding: 4
        closePolicy: Popup.CloseOnPressOutsideParent
        focus: false
        background: Rectangle { color: "#FFFBF2"; radius: 8; border.color: Tema.madeiraClara; border.width: 1 }
        contentItem: ListView {
            id: lista
            implicitHeight: contentHeight
            interactive: false
            currentIndex: -1
            delegate: Rectangle {
                required property var modelData
                required property int index
                width: ListView.view.width
                height: 34
                radius: 6
                color: (ListView.isCurrentItem || mouse.containsMouse) ? Tema.papelEscuro : "transparent"
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 10
                    anchors.rightMargin: 10
                    Text { text: modelData.nome; color: Tema.texto; font.pixelSize: Tema.fonte }
                    // remédio: mostra o princípio ativo; outros itens: categoria e local
                    Text {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignRight
                        elide: Text.ElideRight
                        text: modelData.principio ? modelData.principio
                              : modelData.categoria + (modelData.local && modelData.local !== campo.local
                                ? "  ·  " + (itens.locais[modelData.local] || "") : "")
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fontePequena
                    }
                    Rectangle {
                        visible: modelData.doCatalogo === true
                        radius: 8
                        color: Tema.papelEscuro
                        implicitWidth: tagCatalogo.implicitWidth + 12
                        implicitHeight: 18
                        Text { id: tagCatalogo; anchors.centerIn: parent; text: "catálogo"; color: Tema.textoSuave; font.pixelSize: 11 }
                    }
                }
                MouseArea {
                    id: mouse
                    anchors.fill: parent
                    hoverEnabled: true
                    onClicked: campo.usar(index)
                }
            }
        }
    }
}
