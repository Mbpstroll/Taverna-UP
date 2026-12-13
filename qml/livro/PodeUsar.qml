// Etapa 3, no item aberto do livro: como ele conta nas receitas.
// "Tenho sempre" (água, gelo, sal): conta sempre como tem. "Pode usar no lugar": Suco de limão pode usar Limão.
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: pu
    property var item: ({})
    signal avisar(string texto, bool erro)

    spacing: 6

    function ligar() {
        if (campo.aceitarSeMarcada()) return
        const nome = campo.text.trim()
        if (!nome) { campo.forceActiveFocus(); return }
        if (itens.ligar(pu.item.id, nome)) {
            campo.text = ""
            avisar("Nas receitas, " + pu.item.nome + " pode usar " + nome + ".", false)
        }
    }

    Rotulo { texto: "Nas receitas"; Layout.topMargin: 6 }
    RowLayout {
        spacing: 8
        Chip {
            objectName: "chipSempreTem"
            texto: (pu.item.sempreTem ? "✓ " : "") + "Tenho sempre, não precisa cadastrar"
            ativo: pu.item.sempreTem === true
            corAtiva: Tema.ok
            onClicked: itens.definirSempreTem(pu.item.id, !pu.item.sempreTem)
        }
    }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: pu.item.sempreTem
              ? "Conta sempre como \"tem\" nas receitas, mesmo sem estar no estoque. Bom pra água, gelo e sal."
              : "Marque pra coisas que nunca faltam e você não cadastra (água, gelo, sal)."
        color: Tema.textoFraco
        font.pixelSize: Tema.fontePequena
    }

    Text { text: "Pode usar no lugar"; color: Tema.textoSuave; font.pixelSize: Tema.fontePequena; font.bold: true; Layout.topMargin: 4 }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: "Se a receita pedir " + (pu.item.nome || "este item") + " e não tiver em casa, vale ter um destes (ex: Suco de limão pode usar Limão)."
        textFormat: Text.PlainText
        color: Tema.textoFraco
        font.pixelSize: Tema.fontePequena
    }
    Flow {
        Layout.fillWidth: true
        spacing: 6
        visible: (pu.item.podeUsar || []).length > 0
        Repeater {
            model: pu.item.podeUsar || []
            delegate: Rectangle {
                required property var modelData
                radius: 13
                color: Tema.papelEscuro
                border.color: Tema.papelLinha
                implicitWidth: linhaLigado.implicitWidth + 16
                implicitHeight: 28
                Row {
                    id: linhaLigado
                    anchors.centerIn: parent
                    spacing: 6
                    Text { text: modelData.nome; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fontePequena + 1 }
                    Text {
                        text: "✕"
                        color: Tema.textoSuave
                        font.pixelSize: Tema.fontePequena + 1
                        MouseArea {
                            anchors.fill: parent
                            anchors.margins: -4
                            cursorShape: Qt.PointingHandCursor
                            onClicked: itens.desligar(pu.item.id, modelData.id)
                        }
                    }
                }
            }
        }
    }
    RowLayout {
        Layout.fillWidth: true
        spacing: 6
        CampoItem {
            id: campo
            objectName: "campoPodeUsar"
            Layout.fillWidth: true
            placeholderText: "Ligar a outro item do livro…"
            onAccepted: pu.ligar()
        }
        Botao { objectName: "botaoLigar"; texto: "Ligar"; tipo: "suave"; compacto: true; onClicked: pu.ligar() }
    }
}
