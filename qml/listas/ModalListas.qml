// Cesta do mercador: as listas de compras salvas. Começa nas listas abertas e no histórico; clicar abre a lista.
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Modal {
    id: ml
    titulo: "Cesta do mercador"
    subtitulo: listaAberta ? "" : abertas.length + (abertas.length === 1 ? " lista aberta" : " listas abertas")
               + (historico.length ? "  ·  " + historico.length + " no histórico" : "")
    width: Math.min(860, parent ? parent.width * 0.92 : 860)
    height: Math.min(680, parent ? parent.height * 0.9 : 680)

    property int listaAberta: 0
    property var abertas: []
    property var historico: []
    property string aviso: ""
    property bool avisoErro: false

    function abrir() { listaAberta = 0; aviso = ""; recarregar(); open() }
    function abrirLista(id) { listaAberta = id; if (!visible) open() }
    function recarregar() { abertas = listas.abertas(); historico = listas.historico() }
    function novaLista() {
        const nome = campoNova.text.trim() || listas.nomeLivre("Lista nova")
        const id = listas.criar(nome)
        if (id) { campoNova.text = ""; abrirLista(id) }
    }
    Connections {
        target: listas
        function onDadosMudaram() { if (ml.visible) ml.recarregar() }
        function onErro(texto) { if (ml.visible && !ml.listaAberta) { ml.aviso = texto; ml.avisoErro = true; timerAviso.restart() } }
    }
    Timer { id: timerAviso; interval: 5000; onTriggered: ml.aviso = "" }

    Item {
        anchors.fill: parent
        anchors.margins: 18

        // ---------- início: listas abertas e histórico ----------
        ColumnLayout {
            anchors.fill: parent
            visible: ml.listaAberta === 0
            spacing: 8
            RowLayout {
                Layout.fillWidth: true
                spacing: 6
                Campo {
                    id: campoNova
                    objectName: "campoNovaLista"
                    Layout.fillWidth: true
                    placeholderText: "Nome da lista nova: ex. Churrasco de sábado"
                    onAccepted: ml.novaLista()
                }
                Botao { objectName: "botaoNovaLista"; texto: "+ Nova lista"; onClicked: ml.novaLista() }
            }
            Text {
                visible: ml.aviso !== ""
                text: ml.aviso
                textFormat: Text.PlainText
                color: ml.avisoErro ? Tema.vencidoTexto : Tema.okTexto
                font.pixelSize: Tema.fontePequena + 1
                font.bold: true
            }
            ScrollView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                contentWidth: availableWidth
                ColumnLayout {
                    width: parent.width
                    spacing: 6
                    Text { text: "Listas abertas"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
                    Repeater {
                        model: ml.abertas
                        delegate: Rectangle {
                            required property var modelData
                            Layout.fillWidth: true
                            height: 52
                            radius: 8
                            color: areaLista.containsMouse ? "#F0E1C2" : Tema.papelEscuro
                            border.color: Tema.papelLinha
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 14
                                anchors.rightMargin: 14
                                Text {
                                    text: (modelData.fixa ? "★ " : "") + modelData.nome
                                    textFormat: Text.PlainText
                                    color: Tema.texto
                                    font.pixelSize: Tema.fonte + 1
                                    font.bold: true
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                }
                                Text { text: modelData.resumo; color: modelData.fixa && modelData.pendentes ? Tema.vencendoTexto : Tema.textoSuave; font.pixelSize: Tema.fonte }
                                Text { text: "›"; color: Tema.textoSuave; font.pixelSize: Tema.fonteTitulo }
                            }
                            MouseArea {
                                id: areaLista
                                objectName: "abrirLista_" + modelData.nome
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: ml.abrirLista(modelData.id)
                            }
                        }
                    }
                    Text { text: "Histórico"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true; Layout.topMargin: 10 }
                    Text {
                        visible: ml.historico.length === 0
                        text: "Nenhuma lista concluída ainda."
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fonte
                    }
                    Repeater {
                        model: ml.historico
                        delegate: Rectangle {
                            id: linhaHist
                            required property var modelData
                            property bool confirmando: false
                            Layout.fillWidth: true
                            height: 46
                            radius: 8
                            color: "transparent"
                            border.color: Tema.papelLinha
                            RowLayout {
                                anchors.fill: parent
                                anchors.leftMargin: 14
                                anchors.rightMargin: 8
                                spacing: 8
                                Text {
                                    text: linhaHist.modelData.nome
                                    textFormat: Text.PlainText
                                    color: Tema.texto
                                    font.pixelSize: Tema.fonte
                                    font.bold: true
                                    elide: Text.ElideRight
                                    Layout.fillWidth: true
                                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: ml.abrirLista(linhaHist.modelData.id) }
                                }
                                Text {
                                    text: linhaHist.modelData.concluidaEm + "  ·  " + linhaHist.modelData.comprados
                                          + (linhaHist.modelData.comprados === 1 ? " comprado" : " comprados")
                                    color: Tema.textoFraco
                                    font.pixelSize: Tema.fontePequena + 1
                                }
                                Botao { texto: "Ver"; tipo: "fantasma"; compacto: true; onClicked: ml.abrirLista(linhaHist.modelData.id) }
                                Botao {
                                    objectName: "usarDeNovo_" + linhaHist.modelData.nome
                                    texto: "Usar de novo"
                                    tipo: "suave"
                                    compacto: true
                                    onClicked: { const id = listas.usarDeNovo(linhaHist.modelData.id); if (id) ml.abrirLista(id) }
                                }
                                Botao {
                                    texto: linhaHist.confirmando ? "Certeza?" : "Apagar"
                                    tipo: linhaHist.confirmando ? "perigo" : "fantasma"
                                    compacto: true
                                    onClicked: {
                                        if (linhaHist.confirmando) listas.apagar(linhaHist.modelData.id)
                                        else { linhaHist.confirmando = true; timerConfirma.restart() }
                                    }
                                    Timer { id: timerConfirma; interval: 3000; onTriggered: linhaHist.confirmando = false }
                                }
                            }
                        }
                    }
                }
            }
        }

        // ---------- uma lista ----------
        DetalheLista {
            anchors.fill: parent
            visible: ml.listaAberta !== 0
            listaId: ml.listaAberta
            onVoltar: texto => { ml.listaAberta = 0; ml.recarregar(); ml.aviso = texto; ml.avisoErro = false; if (texto) timerAviso.restart() }
            onAbrirOutra: id => ml.abrirLista(id)
        }
    }
}
