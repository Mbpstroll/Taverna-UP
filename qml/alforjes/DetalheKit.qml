// Um alforje aberto: o que está dentro (com aviso de "vence antes da volta") e o que dá pra pegar da botica
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: d
    property int kitId: 0
    property var kit: ({ itens: [] })
    property var botica: []
    property bool confirmando: false

    signal voltar()

    spacing: 12

    function recarregar() {
        if (!kitId) return
        kit = alforjes.obter(kitId)
        botica = alforjes.disponiveis()
        confirmando = false
    }
    onKitIdChanged: recarregar()

    Timer { id: timerConfirma; interval: 3000; onTriggered: d.confirmando = false }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Alforjes"; tipo: "fantasma"; onClicked: d.voltar() }
        ColumnLayout {
            spacing: 0
            Text { text: d.kit.nome || ""; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fonte + 3; font.bold: true }
            Text {
                text: (d.kit.ida ? "ida " + formato.dataCurta(d.kit.ida) + "  ·  " : "")
                      + (d.kit.volta ? "volta " + formato.dataCurta(d.kit.volta) : "sem data de volta")
                color: Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
            }
        }
        Item { Layout.fillWidth: true }
        Botao {
            texto: d.confirmando ? "Devolver tudo e desmontar?" : "Desmontar"
            tipo: d.confirmando ? "perigo" : "suave"
            onClicked: {
                if (d.confirmando) { alforjes.desmontar(d.kitId); d.voltar() }
                else { d.confirmando = true; timerConfirma.restart() }
            }
            ToolTip.visible: hovered && !d.confirmando; ToolTip.delay: 500
            ToolTip.text: "Devolve tudo pra botica e apaga o alforje"
        }
    }

    RowLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 16

        // ---------- dentro do alforje ----------
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredWidth: 1
            spacing: 6
            Text { text: "No alforje (" + (d.kit.itens || []).length + ")"; color: Tema.texto; font.pixelSize: Tema.fonte + 1; font.bold: true }
            ListView {
                id: dentro
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                spacing: 6
                model: d.kit.itens || []
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                delegate: Rectangle {
                    id: linhaDentro
                    required property var modelData
                    readonly property string aviso: modelData.status === "vencido" ? "vencido"
                                                    : modelData.venceAntes ? "vencendo" : ""
                    width: ListView.view.width - 10
                    height: 62
                    radius: 8
                    color: aviso ? Tema.fundoStatus(aviso) : "#FFF8EA"
                    border.color: Tema.papelLinha
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 8
                        spacing: 6
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1
                            Text { Layout.fillWidth: true; elide: Text.ElideRight; text: modelData.nome; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fonte; font.bold: true }
                            Text {
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                                text: modelData.quantidadeTexto + "  ·  "
                                      + (modelData.validade ? (modelData.pelaAbertura ? "aberto, até " : "até ") + formato.dataCurta(modelData.validade) : "sem data")
                                color: Tema.textoSuave
                                font.pixelSize: Tema.fontePequena
                            }
                            Text {
                                visible: linhaDentro.aviso !== ""
                                text: modelData.status === "vencido" ? "Já venceu" : "Vence antes da volta"
                                color: Tema.textoStatus(linhaDentro.aviso)
                                font.pixelSize: Tema.fontePequena
                                font.bold: true
                            }
                        }
                        Botao {
                            texto: "Usei 1"; tipo: "fantasma"; compacto: true
                            onClicked: alforjes.usar(modelData.id)
                            ToolTip.visible: hovered; ToolTip.delay: 500; ToolTip.text: "Usei na viagem: não volta pra botica"
                        }
                        Botao {
                            texto: "Devolver"; tipo: "suave"; compacto: true
                            onClicked: alforjes.devolver(modelData.id, "")
                            ToolTip.visible: hovered; ToolTip.delay: 500; ToolTip.text: "Volta tudo pra botica"
                        }
                    }
                }
                Text {
                    anchors.centerIn: parent
                    width: parent.width * 0.8
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WordWrap
                    visible: dentro.count === 0
                    text: "Vazio. Pegue os remédios da botica ao lado."
                    color: Tema.textoFraco
                    font.pixelSize: Tema.fonte
                }
            }
        }

        Rectangle { Layout.fillHeight: true; width: 1; color: Tema.papelLinha }

        // ---------- pegar da botica ----------
        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.preferredWidth: 1
            spacing: 6
            Text { text: "Pegar da botica"; color: Tema.texto; font.pixelSize: Tema.fonte + 1; font.bold: true }
            ListView {
                id: fora
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                spacing: 6
                model: d.botica
                ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
                delegate: Rectangle {
                    id: linhaFora
                    required property var modelData
                    readonly property bool venceAntes: !!(modelData.validade && d.kit.volta && modelData.validade < d.kit.volta)
                    width: ListView.view.width - 10
                    height: 52
                    radius: 8
                    color: "#FFF8EA"
                    border.color: Tema.papelLinha
                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 8
                        spacing: 6
                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1
                            Text { Layout.fillWidth: true; elide: Text.ElideRight; text: modelData.nome; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fonte; font.bold: true }
                            Text {
                                Layout.fillWidth: true
                                elide: Text.ElideRight
                                text: modelData.quantidadeTexto + "  ·  "
                                      + (modelData.validade ? "até " + formato.dataCurta(modelData.validade) : "sem data")
                                      + (linhaFora.venceAntes ? "  ·  vence antes da volta" : "")
                                color: linhaFora.venceAntes ? Tema.vencendoTexto : Tema.textoSuave
                                font.pixelSize: Tema.fontePequena
                            }
                        }
                        Botao { texto: "+1"; tipo: "fantasma"; compacto: true; visible: modelData.quantidade > 1; onClicked: alforjes.colocar(d.kitId, modelData.id, "1") }
                        Botao { texto: "Pegar tudo"; tipo: "suave"; compacto: true; onClicked: alforjes.colocar(d.kitId, modelData.id, "") }
                    }
                }
                Text {
                    anchors.centerIn: parent
                    width: parent.width * 0.8
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.WordWrap
                    visible: fora.count === 0
                    text: "A botica está vazia."
                    color: Tema.textoFraco
                    font.pixelSize: Tema.fonte
                }
            }
        }
    }
}
