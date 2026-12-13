// Um item dentro de uma lista de compras: pendente (Retirar, ✓ Comprei, Mandar pra lista…) ou riscado (Desfazer)
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: linha
    property var item
    property bool fixa: false          // está na "Faltando em casa"
    property bool somenteVer: false    // lista do histórico
    property var outrasListas: []      // pro "Mandar pra lista…" (listas com nome abertas)
    signal retirar()
    signal comprei()
    signal desfazer()
    signal mandar(int listaId)

    readonly property bool riscado: item.comprado === true
    height: 52
    radius: 8
    color: riscado ? "transparent" : item.acabou ? Tema.vencidoFundo : item.automatico ? Tema.vencendoFundo : Tema.papelEscuro
    border.color: riscado ? Tema.papelLinha : Qt.darker(color, 1.12)

    RowLayout {
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 8
        spacing: 10
        MarcaItem {
            Layout.preferredWidth: 34
            Layout.preferredHeight: 34
            nome: linha.item.nome
            foto: linha.item.foto
            opacity: linha.riscado ? 0.5 : 1
        }
        ColumnLayout {
            spacing: 1
            Layout.fillWidth: true
            Text {
                objectName: "nomeLista_" + linha.item.nome
                text: linha.item.nome
                textFormat: Text.PlainText
                color: linha.riscado ? Tema.textoFraco : Tema.texto
                font.pixelSize: Tema.fonte + 1
                font.bold: !linha.riscado
                font.strikeout: linha.riscado
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
            Text {
                text: linha.riscado ? linha.item.textoComprado
                      : (linha.item.automatico ? "sempre ter em casa  ·  " : "") + (linha.item.texto || "")
                visible: text !== ""
                textFormat: Text.PlainText
                color: linha.item.acabou ? Tema.vencidoTexto : Tema.textoSuave
                font.pixelSize: Tema.fontePequena + 1
                elide: Text.ElideRight
                Layout.fillWidth: true
            }
        }
        // "Mandar pra lista…": só na "Faltando em casa", copia o item pra uma lista com nome
        Botao {
            objectName: "mandar_" + linha.item.nome
            visible: linha.fixa && !linha.riscado && !linha.somenteVer
            texto: "Mandar pra lista…"
            tipo: "fantasma"
            compacto: true
            onClicked: menuListas.open()
            Menu {
                id: menuListas
                y: parent.height
                Repeater {
                    model: linha.outrasListas
                    delegate: MenuItem {
                        required property var modelData
                        text: modelData.nome
                        onTriggered: linha.mandar(modelData.id)
                    }
                }
                MenuItem {
                    visible: linha.outrasListas.length === 0
                    height: visible ? implicitHeight : 0
                    enabled: false
                    text: "Crie uma lista com nome primeiro"
                }
            }
        }
        Botao {
            objectName: "retirar_" + linha.item.nome
            visible: !linha.riscado && !linha.somenteVer && !linha.item.automatico
            texto: "Retirar"
            tipo: "fantasma"
            compacto: true
            onClicked: linha.retirar()
            ToolTip.visible: hovered
            ToolTip.delay: 400
            ToolTip.text: "Tira da lista sem comprar"
        }
        Botao {
            objectName: "comprei_" + linha.item.nome
            visible: !linha.riscado && !linha.somenteVer
            texto: "✓ Comprei"
            tipo: "suave"
            compacto: true
            onClicked: linha.comprei()
            ToolTip.visible: hovered
            ToolTip.delay: 400
            ToolTip.text: "Guarda em " + linha.item.localNome + ". A validade fica pra conferir"
        }
        Botao {
            objectName: "desfazer_" + linha.item.nome
            visible: linha.riscado && !linha.somenteVer
            texto: "Desfazer"
            tipo: "fantasma"
            compacto: true
            onClicked: linha.desfazer()
        }
    }
}
