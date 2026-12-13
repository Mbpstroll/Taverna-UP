// Um ingrediente em bloco no editor de receita: foto (ou inicial), nome, quantidade e unidade
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: b
    property alias quantidade: campoQtd.text
    property alias unidade: campoUnidade.text
    property alias nome: campoNome.text
    signal remover()

    width: 196
    implicitHeight: coluna.implicitHeight + 24
    radius: 10
    color: Tema.papelEscuro
    border.color: Tema.papelLinha

    ColumnLayout {
        id: coluna
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 12
        spacing: 8

        MarcaItem {
            Layout.alignment: Qt.AlignHCenter
            Layout.preferredWidth: 64
            Layout.preferredHeight: 64
            nome: campoNome.text
            foto: itens.fotoDoNome(campoNome.text)
        }
        CampoItem {
            id: campoNome
            Layout.fillWidth: true
            placeholderText: "ingrediente"
            horizontalAlignment: Text.AlignHCenter
            onEscolhida: s => { if (campoUnidade.text === "" && s.unidade) campoUnidade.text = s.unidade }
        }
        EtiquetaNovo {
            Layout.alignment: Qt.AlignHCenter
            visible: campoNome.novo
        }
        RowLayout {
            Layout.fillWidth: true
            spacing: 6
            Campo { id: campoQtd; Layout.preferredWidth: 58; placeholderText: "qtd"; horizontalAlignment: Text.AlignHCenter }
            CampoUnidade { id: campoUnidade; Layout.fillWidth: true }
        }
    }
    Botao {
        anchors.top: parent.top
        anchors.right: parent.right
        anchors.margins: 4
        texto: "✕"
        tipo: "fantasma"
        compacto: true
        onClicked: b.remover()
    }
}
