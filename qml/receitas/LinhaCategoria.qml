// Uma categoria na tela de gerenciar (B-27): renomear e, se foi criada por você, apagar
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: l
    property var categoria: ({})
    property var outras: []            // pra onde podem ir as receitas ao apagar
    property bool apagando: false
    signal pedirApagar()
    signal cancelarApagar()

    readonly property bool mudou: campoNome.text.trim() !== "" && campoNome.text.trim() !== categoria.nome
    readonly property int nReceitas: categoria.receitas || 0

    implicitHeight: coluna.implicitHeight + 20
    radius: 8
    color: apagando ? Tema.vencidoFundo : Tema.papelEscuro
    border.color: Tema.papelLinha

    onCategoriaChanged: campoNome.text = categoria.nome || ""

    ColumnLayout {
        id: coluna
        anchors.fill: parent
        anchors.margins: 10
        spacing: 8

        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            Campo {
                id: campoNome
                Layout.preferredWidth: 240
                maximumLength: 30
                onAccepted: if (l.mudou) receitas.renomearCategoria(l.categoria.id, text)
            }
            Botao {
                texto: "Salvar nome"
                compacto: true
                visible: l.mudou
                onClicked: receitas.renomearCategoria(l.categoria.id, campoNome.text)
            }
            Text {
                text: l.nReceitas === 0 ? "nenhuma receita" : l.nReceitas + (l.nReceitas === 1 ? " receita" : " receitas")
                color: Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
            }
            Item { Layout.fillWidth: true }
            Text {
                visible: l.categoria.padrao === true
                text: "vem com o app"
                color: Tema.textoFraco
                font.pixelSize: Tema.fontePequena
            }
            Botao {
                visible: l.categoria.padrao !== true && !l.apagando
                texto: "Apagar"
                tipo: "fantasma"
                compacto: true
                onClicked: l.pedirApagar()
            }
        }

        RowLayout {
            visible: l.apagando
            Layout.fillWidth: true
            spacing: 8
            Text {
                text: l.nReceitas === 0 ? "Apagar essa categoria?"
                                        : (l.nReceitas === 1 ? "A receita dela vai pra:" : "As " + l.nReceitas + " receitas dela vão pra:")
                color: Tema.vencidoTexto
                font.pixelSize: Tema.fonte
                font.bold: true
            }
            Seletor {
                id: destino
                visible: l.nReceitas > 0
                Layout.preferredWidth: 200
                model: l.outras
                textRole: "nome"
            }
            Item { Layout.fillWidth: true }
            Botao { texto: "Cancelar"; tipo: "fantasma"; compacto: true; onClicked: l.cancelarApagar() }
            Botao {
                texto: "Apagar"
                tipo: "perigo"
                compacto: true
                onClicked: {
                    const para = l.nReceitas > 0 && destino.currentIndex >= 0 ? l.outras[destino.currentIndex].id : 0
                    receitas.apagarCategoria(l.categoria.id, para)
                }
            }
        }
    }
}
