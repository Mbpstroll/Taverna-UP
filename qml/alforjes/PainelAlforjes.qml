// Alforjes (B-21): aba da botica com os kits de viagem; troca entre a lista e o kit aberto
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"
import "../estoque"

Item {
    id: p
    property var kits: []
    property int kitAberto: 0
    property string mensagem: ""

    function recarregar() {
        kits = alforjes.listar()
        if (kitAberto) detalhe.recarregar()
    }
    onVisibleChanged: if (visible) recarregar()
    function abrirKit(id) { kitAberto = id; detalhe.recarregar() }
    function criar() {
        if (campoIda.naoEntendida || campoVolta.naoEntendida) { mensagem = "Não entendi uma das datas. Use dd/mm/aaaa."; return }
        const id = alforjes.criar(campoNome.text, campoIda.iso, campoVolta.iso)
        if (id) {
            campoNome.text = ""; campoIda.definir(""); campoVolta.definir("")
            mensagem = ""
            abrirKit(id)
        }
    }

    Connections {
        target: alforjes
        function onErro(texto) { if (p.visible) p.mensagem = texto }
    }
    Connections {
        target: estoque
        function onDadosMudaram() { if (p.visible) p.recarregar() }
    }

    // ---------- lista ----------
    ColumnLayout {
        anchors.fill: parent
        visible: p.kitAberto === 0
        spacing: 12

        Rectangle {
            Layout.fillWidth: true
            implicitHeight: novo.implicitHeight + 28
            radius: Tema.raio
            color: Tema.papelEscuro
            border.color: Tema.papelLinha

            ColumnLayout {
                id: novo
                anchors.fill: parent
                anchors.margins: 14
                spacing: 8
                Text { text: "Montar alforje novo"; color: Tema.texto; font.pixelSize: Tema.fonte + 1; font.bold: true }
                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8
                    ColumnLayout {
                        Layout.fillWidth: true
                        spacing: 3
                        Rotulo { texto: "Nome" }
                        Campo { id: campoNome; Layout.fillWidth: true; placeholderText: "Ex: Viagem pra SC, mochila, carro"; onAccepted: p.criar() }
                    }
                    ColumnLayout {
                        spacing: 3
                        Rotulo { texto: "Ida (opcional)" }
                        CampoValidade { id: campoIda; Layout.preferredWidth: 130; onAccepted: p.criar() }
                    }
                    ColumnLayout {
                        spacing: 3
                        Rotulo { texto: "Volta (opcional)" }
                        CampoValidade { id: campoVolta; Layout.preferredWidth: 130; onAccepted: p.criar() }
                    }
                    Botao { Layout.alignment: Qt.AlignBottom; texto: "Montar"; enabled: campoNome.text.trim() !== ""; onClicked: p.criar() }
                }
                Text {
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    text: p.mensagem || "Com a data de volta, o alforje avisa se algum remédio vence antes de você voltar."
                    textFormat: Text.PlainText
                    color: p.mensagem ? Tema.vencidoTexto : Tema.textoFraco
                    font.pixelSize: Tema.fontePequena
                }
            }
        }

        ListView {
            id: listaKits
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 6
            model: p.kits
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

            delegate: Rectangle {
                required property var modelData
                width: ListView.view.width - 12
                height: 58
                radius: 8
                color: mouseKit.containsMouse ? "#FBF2E0" : "#FFF8EA"
                border.color: Tema.papelLinha
                MouseArea { id: mouseKit; anchors.fill: parent; hoverEnabled: true; cursorShape: Qt.PointingHandCursor; onClicked: p.abrirKit(modelData.id) }
                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 16
                    anchors.rightMargin: 12
                    spacing: 10
                    ColumnLayout {
                        spacing: 2
                        Text { text: modelData.nome; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fonte + 1; font.bold: true }
                        Text {
                            text: (modelData.ida ? "ida " + formato.dataCurta(modelData.ida) + "  ·  " : "")
                                  + (modelData.volta ? "volta " + formato.dataCurta(modelData.volta) + "  ·  " : "")
                                  + modelData.quantos + (modelData.quantos === 1 ? " remédio" : " remédios")
                            color: Tema.textoSuave
                            font.pixelSize: Tema.fontePequena + 1
                        }
                    }
                    Item { Layout.fillWidth: true }
                    Rectangle {
                        visible: modelData.avisos > 0
                        radius: 11
                        color: Tema.vencidoFundo
                        implicitWidth: tAviso.implicitWidth + 18
                        implicitHeight: 22
                        Text {
                            id: tAviso
                            anchors.centerIn: parent
                            text: modelData.avisos + (modelData.avisos === 1 ? " vence antes da volta" : " vencem antes da volta")
                            color: Tema.vencidoTexto
                            font.pixelSize: Tema.fontePequena
                            font.bold: true
                        }
                    }
                    Text { text: "Abrir  ›"; color: Tema.textoSuave; font.pixelSize: Tema.fonte }
                }
            }

            Text {
                anchors.centerIn: parent
                width: parent.width * 0.7
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                visible: listaKits.count === 0
                text: "Nenhum alforje ainda.\nMonte um pra viagem, pra mochila ou pro carro."
                color: Tema.textoFraco
                font.pixelSize: Tema.fonte + 1
            }
        }
    }

    // ---------- kit aberto ----------
    DetalheKit {
        id: detalhe
        anchors.fill: parent
        visible: p.kitAberto !== 0
        kitId: p.kitAberto
        onVoltar: { p.kitAberto = 0; p.recarregar() }
    }
}
