// Uma receita aberta. Hierarquia: nome e foto à esquerda,
// ingredientes em grade à direita, modo de preparo embaixo ocupando a largura toda.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: d
    property var r: ({})
    property bool confirmandoExclusao: false

    signal voltar()
    signal editar(int receitaId)

    spacing: 14

    function carregar(receitaId) {
        r = receitas.obter(receitaId)
        confirmandoExclusao = false
        rolagem.ScrollBar.vertical.position = 0
    }

    Connections {
        target: receitas
        function onDadosMudaram() {
            if (!d.visible || !d.r.id) return
            const nova = receitas.obter(d.r.id)
            if (nova.id) d.r = nova
            else d.voltar()            // foi apagada
        }
    }
    Timer { id: timerConfirma; interval: 3000; onTriggered: d.confirmandoExclusao = false }

    // ---------- barra de ações ----------
    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Voltar"; tipo: "fantasma"; onClicked: d.voltar() }
        Item { Layout.fillWidth: true }
        Botao {
            texto: d.r.favorita ? "★ Favorita" : "☆ Favoritar"
            tipo: "suave"
            onClicked: receitas.alternarFavorita(d.r.id)
        }
        Botao { texto: "Editar"; tipo: "suave"; onClicked: d.editar(d.r.id) }
        Botao {
            texto: d.confirmandoExclusao ? "Apagar mesmo?" : "Apagar"
            tipo: d.confirmandoExclusao ? "perigo" : "fantasma"
            onClicked: {
                if (d.confirmandoExclusao) receitas.remover(d.r.id)
                else { d.confirmandoExclusao = true; timerConfirma.restart() }
            }
        }
    }

    ScrollView {
        id: rolagem
        Layout.fillWidth: true
        Layout.fillHeight: true
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 26

            RowLayout {
                Layout.fillWidth: true
                spacing: 28

                // ---------- esquerda: nome e foto ----------
                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    Layout.preferredWidth: 360
                    Layout.maximumWidth: 360
                    spacing: 12

                    Text {
                        Layout.fillWidth: true
                        text: d.r.nome || ""
                        textFormat: Text.PlainText
                        wrapMode: Text.WordWrap
                        horizontalAlignment: Text.AlignHCenter
                        color: Tema.texto
                        font.pixelSize: Tema.fonteTitulo + 6
                        font.bold: true
                    }
                    Foto {
                        Layout.preferredWidth: 360
                        Layout.preferredHeight: 360
                        fonte: d.r.foto || ""
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        spacing: 8
                        Repeater {
                            model: d.r.categorias || []
                            delegate: Chip { required property string modelData; texto: modelData; ativo: true; enabled: false }
                        }
                        Item { Layout.fillWidth: true }
                        Text {
                            visible: (d.r.fonteNome || "") !== ""
                            text: "receita: " + (d.r.fonteNome || "")
                            color: Tema.textoFraco
                            font.pixelSize: Tema.fontePequena
                        }
                    }
                }

                // ---------- direita: ingredientes em grade ----------
                ColumnLayout {
                    id: colunaIngredientes
                    Layout.alignment: Qt.AlignTop
                    Layout.fillWidth: true
                    spacing: 16

                    Text {
                        Layout.fillWidth: true
                        text: "Ingredientes"
                        horizontalAlignment: Text.AlignHCenter
                        color: Tema.texto
                        font.pixelSize: Tema.fonteTitulo
                        font.bold: true
                    }
                    GridLayout {
                        Layout.fillWidth: true
                        columns: Math.max(2, Math.floor(colunaIngredientes.width / 150))
                        columnSpacing: 10
                        rowSpacing: 18
                        Repeater {
                            model: d.r.ingredientes || []
                            delegate: BlocoIngrediente {
                                required property var modelData
                                Layout.fillWidth: true
                                Layout.alignment: Qt.AlignTop
                                ingrediente: modelData
                            }
                        }
                    }
                    Text {
                        Layout.fillWidth: true
                        horizontalAlignment: Text.AlignHCenter
                        visible: (d.r.ingredientes || []).length === 0
                        text: "Nenhum ingrediente cadastrado."
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fonte
                    }
                }
            }

            // ---------- embaixo: modo de preparo ----------
            Rectangle { Layout.fillWidth: true; height: 1; color: Tema.papelLinha }
            ColumnLayout {
                Layout.fillWidth: true
                Layout.bottomMargin: 10
                spacing: 10
                Text {
                    Layout.fillWidth: true
                    text: "Modo de preparo"
                    horizontalAlignment: Text.AlignHCenter
                    color: Tema.texto
                    font.pixelSize: Tema.fonteTitulo
                    font.bold: true
                }
                Text {
                    Layout.fillWidth: true
                    visible: (d.r.preparo || "") !== ""
                    text: d.r.preparo || ""
                    textFormat: Text.PlainText
                    wrapMode: Text.WordWrap
                    color: Tema.texto
                    font.pixelSize: Tema.fonte + 1
                    lineHeight: 1.3
                }
                Rectangle {
                    Layout.fillWidth: true
                    visible: (d.r.preparo || "") === ""
                    implicitHeight: semPreparo.implicitHeight + 24
                    radius: 8
                    color: Tema.vencendoFundo
                    RowLayout {
                        id: semPreparo
                        anchors.fill: parent
                        anchors.margins: 12
                        Text {
                            Layout.fillWidth: true
                            text: "Você ainda não escreveu o modo de preparo."
                            color: Tema.vencendoTexto
                            font.pixelSize: Tema.fonte
                            wrapMode: Text.WordWrap
                        }
                        Botao { texto: "Escrever agora"; compacto: true; onClicked: d.editar(d.r.id) }
                    }
                }
            }
        }
    }
}
