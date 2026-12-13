// Ingredientes no editor de receita: em blocos (padrão) ou em lista; a escolha fica guardada
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCore
import ".."
import "../ui"

ColumnLayout {
    id: ie
    objectName: "ingredientesEditor"
    property ListModel modelo
    property string visao: ajustes.visaoIngredientes || "blocos"
    function mudarVisao(nova) { visao = nova; ajustes.visaoIngredientes = nova }
    function novo() { modelo.append({ quantidade: "", unidade: "", nome: "" }) }

    spacing: 10

    Settings {
        id: ajustes
        category: "receitas"
        property string visaoIngredientes: "blocos"
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 6
        Text { text: "Ingredientes"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
        Item { Layout.fillWidth: true }
        Text { text: "qtd aceita 2, 0,5 ou 1/2"; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena; Layout.rightMargin: 6 }
        Chip {
            objectName: "ingVisaoLista"; texto: "☰"; ativo: ie.visao === "lista"; onClicked: ie.mudarVisao("lista")
            ToolTip.visible: hovered; ToolTip.text: "Ingredientes em lista"; ToolTip.delay: 400
        }
        Chip {
            objectName: "ingVisaoBlocos"; texto: "▦"; ativo: ie.visao === "blocos"; onClicked: ie.mudarVisao("blocos")
            ToolTip.visible: hovered; ToolTip.text: "Ingredientes em blocos"; ToolTip.delay: 400
        }
    }
    // Só a visão escolhida existe de cada vez (as duas leem e escrevem no mesmo ie.modelo)
    Loader {
        id: visaoIngredientes
        objectName: "visaoIngredientes"
        Layout.fillWidth: true
        sourceComponent: ie.visao === "lista" ? comLista : comBlocos
    }

    Component {
        id: comLista
        ColumnLayout {
            spacing: 8
            Repeater {
                model: ie.modelo
                delegate: LinhaIngrediente {
                    required property int index
                    required property var model
                    Layout.fillWidth: true
                    quantidade: model.quantidade
                    unidade: model.unidade
                    nome: model.nome
                    onQuantidadeChanged: ie.modelo.setProperty(index, "quantidade", quantidade)
                    onUnidadeChanged: ie.modelo.setProperty(index, "unidade", unidade)
                    onNomeChanged: ie.modelo.setProperty(index, "nome", nome)
                    onRemover: ie.modelo.remove(index)
                }
            }
            Botao { texto: "+ Ingrediente"; tipo: "suave"; compacto: true; onClicked: ie.novo() }
        }
    }
    Component {
        id: comBlocos
        Flow {
            spacing: 10
            Repeater {
                model: ie.modelo
                delegate: BlocoEditarIngrediente {
                    required property int index
                    required property var model
                    quantidade: model.quantidade
                    unidade: model.unidade
                    nome: model.nome
                    onQuantidadeChanged: ie.modelo.setProperty(index, "quantidade", quantidade)
                    onUnidadeChanged: ie.modelo.setProperty(index, "unidade", unidade)
                    onNomeChanged: ie.modelo.setProperty(index, "nome", nome)
                    onRemover: ie.modelo.remove(index)
                }
            }
            // último bloco: adicionar
            Rectangle {
                objectName: "blocoNovoIngrediente"
                width: 196
                height: 180
                radius: 10
                color: areaNovo.containsMouse ? Tema.papelEscuro : "transparent"
                border.color: Tema.papelLinha
                border.width: 2
                Text {
                    anchors.centerIn: parent
                    text: "+ Ingrediente"
                    color: Tema.textoSuave
                    font.pixelSize: Tema.fonte + 1
                    font.bold: true
                }
                MouseArea {
                    id: areaNovo
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: ie.novo()
                }
            }
        }
    }
}
