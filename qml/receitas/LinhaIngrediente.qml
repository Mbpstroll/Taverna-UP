// Uma linha editável de ingrediente: quantidade, unidade, nome
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

RowLayout {
    id: l
    property alias quantidade: campoQtd.text
    property alias unidade: campoUnidade.text
    property alias nome: campoNome.text
    signal remover()

    spacing: 6

    Campo { id: campoQtd; Layout.preferredWidth: 70; placeholderText: "qtd"; horizontalAlignment: Text.AlignHCenter }
    Campo {
        id: campoUnidade
        Layout.preferredWidth: 150
        placeholderText: "unidade"
        // completa com a primeira unidade conhecida que começa igual
        onTextEdited: {
            if (text.length < 2) return
            const achada = receitas.unidades.find(u => u.startsWith(text.toLowerCase()))
            if (achada && achada !== text) {
                const pos = text.length
                text = achada
                select(pos, achada.length)
            }
        }
    }
    CampoItem {
        id: campoNome
        Layout.fillWidth: true
        placeholderText: "ingrediente"
        onEscolhida: s => { if (campoUnidade.text === "" && s.unidade) campoUnidade.text = s.unidade }
        EtiquetaNovo {
            visible: campoNome.novo
            anchors.right: parent.right
            anchors.rightMargin: 8
            anchors.verticalCenter: parent.verticalCenter
        }
    }
    Botao { texto: "✕"; tipo: "fantasma"; compacto: true; width: 30; onClicked: l.remover() }
}
