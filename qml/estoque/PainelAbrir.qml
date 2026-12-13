// "Abri" (B-19): pergunta quantos dias dura depois de aberto, com sugestão e aviso pra conferir a bula
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: p
    property var item: ({})
    property var sugestao: ({ dias: null, tipo: "", origem: "" })
    property string erro: ""
    readonly property bool aberto: !!item.abertoEm

    visible: false
    color: "#992A1A10"
    radius: Tema.raio

    function mostrar(linha) {
        item = linha
        erro = ""
        sugestao = estoque.sugestaoAbertura(linha.id)
        campoDias.text = linha.prazoAberto ? String(linha.prazoAberto) : (sugestao.dias ? String(sugestao.dias) : "")
        visible = true
        campoDias.forceActiveFocus()
        campoDias.selectAll()
    }
    function confirmar() {
        if (estoque.abrir(item.id, campoDias.text, item.abertoEm || "")) visible = false
    }

    Connections {
        target: estoque
        function onErro(texto) { if (p.visible) p.erro = texto }
    }

    MouseArea { anchors.fill: parent; onClicked: p.visible = false }

    Rectangle {
        anchors.centerIn: parent
        width: Math.min(460, parent.width - 40)
        height: conteudo.implicitHeight + 40
        radius: Tema.raio
        color: Tema.papel
        border.color: Tema.madeiraClara
        border.width: 2
        MouseArea { anchors.fill: parent }  // clique dentro não fecha

        ColumnLayout {
            id: conteudo
            anchors.fill: parent
            anchors.margins: 20
            spacing: 10

            Text {
                text: (p.aberto ? "Aberto: " : "Abri: ") + (p.item.nome || "")
                textFormat: Text.PlainText
                color: Tema.texto
                font.pixelSize: Tema.fonte + 4
                font.bold: true
                Layout.fillWidth: true
                elide: Text.ElideRight
            }
            Text {
                visible: p.aberto
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                text: "Aberto em " + formato.dataCurta(p.item.abertoEm || "") + ", dura " + (p.item.prazoAberto || 0)
                      + " dias."
                color: Tema.textoSuave
                font.pixelSize: Tema.fonte
            }
            Text { text: "Quantos dias dura depois de aberto?"; color: Tema.texto; font.pixelSize: Tema.fonte }
            RowLayout {
                spacing: 8
                Campo {
                    id: campoDias
                    Layout.preferredWidth: 90
                    horizontalAlignment: Text.AlignHCenter
                    validator: IntValidator { bottom: 1; top: 3650 }
                    invalido: p.erro !== ""
                    onAccepted: p.confirmar()
                    onTextChanged: p.erro = ""
                }
                Text { text: "dias"; color: Tema.textoSuave; font.pixelSize: Tema.fonte }
            }
            Text {
                Layout.fillWidth: true
                wrapMode: Text.WordWrap
                text: p.sugestao.origem === "seu"
                      ? "É o prazo que você usou da última vez. Confira na bula se continua valendo."
                      : p.sugestao.origem === "comum"
                        ? "Sugestão comum pra " + p.sugestao.tipo + ": " + p.sugestao.dias
                          + " dias. Confira na bula, cada remédio tem o seu prazo."
                        : "Confira na bula quanto tempo dura depois de aberto."
                color: Tema.textoFraco
                font.pixelSize: Tema.fontePequena + 1
            }
            Text {
                visible: p.erro !== ""
                text: p.erro
                textFormat: Text.PlainText
                color: Tema.vencidoTexto
                font.pixelSize: Tema.fontePequena + 1
                font.bold: true
            }
            RowLayout {
                Layout.fillWidth: true
                Layout.topMargin: 6
                spacing: 8
                Botao {
                    visible: p.aberto
                    texto: "Desfazer abertura"
                    tipo: "fantasma"
                    onClicked: { estoque.desfazerAbertura(p.item.id); p.visible = false }
                }
                Item { Layout.fillWidth: true }
                Botao { texto: "Cancelar"; tipo: "suave"; onClicked: p.visible = false }
                Botao { texto: p.aberto ? "Salvar prazo" : "Abri hoje"; enabled: campoDias.text !== ""; onClicked: p.confirmar() }
            }
        }
    }
}
