// Uma linha da lista de estoque
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: linha
    property var item
    property bool destacado: false
    property bool mostrarEtiquetas: false
    property bool confirmandoExclusao: false
    readonly property bool acabou: item && item.quantidade <= 0

    readonly property bool mostrarFotos: item && item.local === "botica" && (item.foto || item.fotoCartela)

    signal editar()
    signal verFoto(string url, string legenda)
    signal abrir()
    readonly property bool podeAbrir: item && estoque.locaisAbrir.indexOf(item.local) >= 0

    height: 60
    radius: 8
    color: destacado ? "#F3DDB8" : (mouse.containsMouse ? "#FBF2E0" : "#FFF8EA")
    border.color: destacado ? Tema.madeiraClara : Tema.papelLinha
    border.width: destacado ? 2 : 1
    opacity: acabou ? 0.7 : 1

    MouseArea {
        id: mouse
        anchors.fill: parent
        hoverEnabled: true
        onClicked: linha.editar()
        cursorShape: Qt.PointingHandCursor
    }

    Rectangle {
        width: 6
        height: parent.height - 12
        anchors.left: parent.left
        anchors.leftMargin: 6
        anchors.verticalCenter: parent.verticalCenter
        radius: 3
        color: Tema.corStatus(linha.item.status)
    }

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 22
        anchors.rightMargin: 10
        spacing: 10

        // botica: miniaturas da caixa e da cartela (B-22), clique amplia
        Row {
            visible: linha.mostrarFotos
            spacing: 4
            Repeater {
                model: [{ url: linha.item.foto, legenda: "caixa" }, { url: linha.item.fotoCartela, legenda: "cartela" }]
                delegate: Rectangle {
                    required property var modelData
                    visible: !!modelData.url
                    width: 42; height: 42; radius: 6
                    color: "#FFFFFF"
                    border.color: miniMouse.containsMouse ? Tema.madeiraClara : Tema.papelLinha
                    Image {
                        anchors.fill: parent; anchors.margins: 3
                        source: modelData.url || ""
                        fillMode: Image.PreserveAspectFit
                        asynchronous: true
                        sourceSize.width: 84
                    }
                    MouseArea {
                        id: miniMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: linha.verFoto(modelData.url, modelData.legenda)
                    }
                    ToolTip.visible: miniMouse.containsMouse; ToolTip.text: "Ver a foto da " + modelData.legenda; ToolTip.delay: 500
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 2
            // RowLayout (e não Row): a largura do nome não depende da largura do pai, então não some ao relayout
            RowLayout {
                spacing: 8
                Layout.fillWidth: true
                Text {
                    id: nomeItem
                    objectName: "nomeItem"
                    text: linha.item.nome
                    textFormat: Text.PlainText
                    color: Tema.texto
                    font.pixelSize: Tema.fonte + 1
                    font.bold: true
                    elide: Text.ElideRight
                    // ocupa o que precisa; só corta com "…" se o nome não couber mesmo
                    Layout.fillWidth: true
                    Layout.preferredWidth: Math.ceil(implicitWidth) + 1  // arredonda pra cima: um fio a menos já corta com "…"
                    Layout.maximumWidth: Math.ceil(implicitWidth) + 1
                }
                Rectangle {
                    visible: linha.acabou
                    radius: 9
                    color: Tema.semFundo
                    Layout.preferredWidth: tagAcabou.implicitWidth + 14
                    Layout.preferredHeight: 18
                    Text { id: tagAcabou; anchors.centerIn: parent; text: "acabou"; color: Tema.semTexto; font.pixelSize: 11; font.bold: true }
                }
            }
            // remédio: princípio ativo no lugar da categoria e a apresentação no fim
            Text {
                Layout.fillWidth: true
                elide: Text.ElideRight
                text: (linha.item.principio || linha.item.categoria)
                      + (linha.mostrarEtiquetas && linha.item.etiquetas.length ? "  ·  pra " + linha.item.etiquetas.join(", ") : "")
                      + (linha.item.apresentacao ? "  ·  " + linha.item.apresentacao : "")
                color: Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
            }
        }

        ColumnLayout {
            spacing: 2
            Layout.preferredWidth: 150
            Layout.alignment: Qt.AlignVCenter
            Rectangle {
                Layout.alignment: Qt.AlignRight
                radius: 11
                color: Tema.fundoStatus(linha.item.status)
                implicitWidth: prazo.implicitWidth + 18
                implicitHeight: 22
                Text {
                    id: prazo
                    anchors.centerIn: parent
                    text: (linha.item.status === "conferir" ? "?  " : "") + linha.item.prazo
                    color: Tema.textoStatus(linha.item.status)
                    font.pixelSize: Tema.fontePequena
                    font.bold: true
                }
            }
            Text {
                Layout.alignment: Qt.AlignRight
                visible: linha.item.temValidade
                text: (linha.item.abertoEm ? "aberto " + formato.dataCurta(linha.item.abertoEm).slice(0, 5) + "  ·  " : "")
                      + (linha.item.pelaAbertura ? "até " : "") + formato.dataBonita(linha.item.validade)
                color: Tema.textoFraco
                font.pixelSize: Tema.fontePequena
            }
        }

        Item {
          Layout.preferredWidth: linha.podeAbrir ? 252 : 186
          Layout.fillHeight: true
          Row {
            spacing: 4
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            Botao {
                visible: linha.podeAbrir
                anchors.verticalCenter: parent.verticalCenter
                texto: linha.item.abertoEm ? "Aberto" : "Abri"
                tipo: linha.item.abertoEm ? "fantasma" : "suave"
                compacto: true
                width: 62
                onClicked: linha.abrir()
                ToolTip.visible: hovered; ToolTip.delay: 500
                ToolTip.text: linha.item.abertoEm ? "Mudar ou desfazer a abertura" : "Abri hoje: a validade passa a contar da abertura"
            }
            Botao {
                texto: "−"; tipo: "suave"; compacto: true; width: 30
                anchors.verticalCenter: parent.verticalCenter
                enabled: linha.item.quantidade > 0
                onClicked: estoque.mudarQuantidade(linha.item.id, -1)
                ToolTip.visible: hovered; ToolTip.text: "Usei 1"; ToolTip.delay: 500
            }
            // quantidade em destaque entre o − e o +
            Rectangle {
                objectName: "caixaQuantidade"
                anchors.verticalCenter: parent.verticalCenter
                width: Math.max(56, numeroQtd.implicitWidth + 16)
                height: 44
                radius: 8
                color: "#FFFFFF"
                border.color: linha.acabou ? Tema.papelLinha : Tema.madeiraClara
                border.width: 1
                Column {
                    anchors.centerIn: parent
                    spacing: -2
                    Text {
                        id: numeroQtd
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: formato.numero(linha.item.quantidade)
                        color: linha.acabou ? Tema.textoFraco : Tema.texto
                        font.pixelSize: Tema.fonte + 6
                        font.bold: true
                    }
                    Text {
                        anchors.horizontalCenter: parent.horizontalCenter
                        text: formato.unidade(linha.item.quantidade, linha.item.unidade)
                        color: Tema.textoSuave
                        font.pixelSize: Tema.fontePequena - 1
                    }
                }
            }
            Botao {
                texto: "+"; tipo: "suave"; compacto: true; width: 30
                anchors.verticalCenter: parent.verticalCenter
                onClicked: estoque.mudarQuantidade(linha.item.id, 1)
                ToolTip.visible: hovered; ToolTip.text: "Mais 1"; ToolTip.delay: 500
            }
            Botao {
                anchors.verticalCenter: parent.verticalCenter
                texto: linha.confirmandoExclusao ? "Jogar fora?" : "✕"
                tipo: linha.confirmandoExclusao ? "perigo" : "fantasma"
                compacto: true
                width: linha.confirmandoExclusao ? implicitWidth : 30
                onClicked: {
                    if (linha.confirmandoExclusao) estoque.remover(linha.item.id)
                    else { linha.confirmandoExclusao = true; confirmaTimer.restart() }
                }
                ToolTip.visible: hovered && !linha.confirmandoExclusao; ToolTip.text: "Excluir"; ToolTip.delay: 500
            }
          }
        }
    }

    Timer { id: confirmaTimer; interval: 3000; onTriggered: linha.confirmandoExclusao = false }
}
