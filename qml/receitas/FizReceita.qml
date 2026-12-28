// "Fiz essa receita" (Etapa 3): mostra o que sai de cada entrada do estoque, dá pra ajustar, e só tira no Confirmar.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: f
    objectName: "fizReceita"
    property string nomeReceita: ""
    property var plano: ({ blocos: [], ficam: [] })
    property var valores: ({})       // {id da entrada: {id, itemId, quantidade, unidade}} como está nos campos
    property string mensagem: ""
    signal voltar()
    signal feita(int quantos)

    spacing: 14

    function carregar(receitaId, nome) {
        nomeReceita = nome
        mensagem = ""
        valores = {}
        plano = cozinha.planoFiz(receitaId)
        rolagem.ScrollBar.vertical.position = 0
    }
    function confirmar() {
        mensagem = ""
        const n = cozinha.confirmarFiz(Object.values(valores))
        if (n > 0) feita(n)
    }

    Connections {
        target: cozinha
        function onErro(texto) { if (f.visible) f.mensagem = texto }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Voltar"; tipo: "fantasma"; onClicked: f.voltar() }
        Text {
            Layout.fillWidth: true
            text: "Fiz: " + f.nomeReceita
            textFormat: Text.PlainText
            elide: Text.ElideRight
            color: Tema.texto
            font.pixelSize: Tema.fonteTitulo
            font.bold: true
        }
    }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: f.plano.blocos.length > 0 ? "Confira quanto sai de cada um. O estoque só muda quando você confirmar."
                                        : "Nenhum ingrediente dessa receita sai do estoque."
        color: Tema.textoSuave
        font.pixelSize: Tema.fonte
    }

    ScrollView {
        id: rolagem
        Layout.fillWidth: true
        Layout.fillHeight: true
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 10

            Repeater {
                model: f.plano.blocos
                delegate: Rectangle {
                    id: bloco
                    required property var modelData
                    Layout.fillWidth: true
                    implicitHeight: conteudo.implicitHeight + 24
                    radius: 8
                    color: Tema.papelEscuro

                    ColumnLayout {
                        id: conteudo
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 8

                        RowLayout {
                            Layout.fillWidth: true
                            spacing: 12
                            Text {
                                Layout.fillWidth: true
                                text: bloco.modelData.nome + "  ·  a receita pede " + bloco.modelData.pede
                                textFormat: Text.PlainText
                                wrapMode: Text.WordWrap
                                color: Tema.texto
                                font.pixelSize: Tema.fonte + 1
                                font.bold: true
                            }
                            Text {
                                visible: text !== ""
                                text: bloco.modelData.aviso
                                color: Tema.vencendoTexto
                                font.pixelSize: Tema.fontePequena + 1
                                font.bold: true
                            }
                        }
                        Repeater {
                            model: bloco.modelData.saidas
                            delegate: RowLayout {
                                id: saida
                                required property var modelData
                                Layout.fillWidth: true
                                spacing: 8
                                Text {
                                    Layout.fillWidth: true
                                    text: saida.modelData.local + "  ·  tem " + saida.modelData.tem
                                    elide: Text.ElideRight
                                    color: Tema.textoSuave
                                    font.pixelSize: Tema.fonte
                                }
                                Text {
                                    text: saida.modelData.prazo
                                    color: saida.modelData.status === "vencendo" ? Tema.vencendoTexto : Tema.textoSuave
                                    font.pixelSize: Tema.fonte
                                    font.bold: saida.modelData.status === "vencendo"
                                }
                                Text { text: "Sai"; color: Tema.texto; font.pixelSize: Tema.fonte; Layout.leftMargin: 12 }
                                Campo {
                                    objectName: "campoSai_" + saida.modelData.id
                                    Layout.preferredWidth: 90
                                    horizontalAlignment: Text.AlignRight
                                    inputMethodHints: Qt.ImhFormattedNumbersOnly
                                    Accessible.name: "Quanto sai de " + bloco.modelData.nome + " em " + saida.modelData.unidade
                                    text: saida.modelData.sai
                                    onTextChanged: f.valores[saida.modelData.id] = {
                                        id: saida.modelData.id, itemId: bloco.modelData.itemId,
                                        quantidade: text, unidade: saida.modelData.unidade
                                    }
                                    onActiveFocusChanged: if (activeFocus) selectAll()
                                    onAccepted: f.confirmar()
                                }
                                Text {
                                    Layout.preferredWidth: 60
                                    text: saida.modelData.unidade
                                    color: Tema.texto
                                    font.pixelSize: Tema.fonte
                                }
                            }
                        }
                    }
                }
            }

            Text {
                Layout.topMargin: 6
                visible: f.plano.ficam.length > 0
                text: "Não mexe no estoque"
                color: Tema.texto
                font.pixelSize: Tema.fonte
                font.bold: true
            }
            Repeater {
                model: f.plano.ficam
                delegate: Text {
                    required property var modelData
                    Layout.fillWidth: true
                    text: modelData.nome + ": " + modelData.texto
                    textFormat: Text.PlainText
                    wrapMode: Text.WordWrap
                    color: Tema.textoSuave
                    font.pixelSize: Tema.fonte
                }
            }
        }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Text {
            Layout.fillWidth: true
            text: f.mensagem
            textFormat: Text.PlainText
            wrapMode: Text.WordWrap
            color: Tema.vencidoTexto
            font.pixelSize: Tema.fonte
            font.bold: true
        }
        Botao { texto: "Cancelar"; tipo: "fantasma"; onClicked: f.voltar() }
        Botao {
            objectName: "botaoConfirmarFiz"
            texto: "Confirmar"
            enabled: f.plano.blocos.length > 0
            onClicked: f.confirmar()
        }
    }
}
