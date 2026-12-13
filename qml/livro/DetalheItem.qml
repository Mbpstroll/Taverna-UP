// Um item aberto no livro de registros: nome, foto, outros nomes, padrões e onde é usado
import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: d
    property var item: ({})
    property string mensagem: ""
    property bool mensagemErro: false
    property int conflitoId: 0
    property bool confirmandoApagar: false

    signal voltar()
    signal juntar(var item, int outroId)

    spacing: 14

    function carregar(id) {
        item = itens.obter(id)
        campoNome.text = item.nome
        campoEtiquetas.text = (item.etiquetas || []).join(", ")
        mensagem = ""
        conflitoId = 0
        confirmandoApagar = false
        seletorCategoria.currentIndex = Math.max(0, categorias.indexOf(item.categoria))
        seletorLocal.currentIndex = Math.max(0, chavesLocais.indexOf(item.local))
        seletorUnidade.currentIndex = Math.max(0, unidades.indexOf(item.unidade))
        seletorMedida.currentIndex = Math.max(0, medidas.indexOf(item.tipoMedida))
    }
    function avisar(texto, erro) { mensagem = texto; mensagemErro = erro; timerMensagem.restart() }
    function renomear() {
        const r = itens.renomear(item.id, campoNome.text)
        if (r.ok) { avisar("Nome trocado em todo o app.", false); carregar(item.id) }
        else if (r.conflito) { conflitoId = r.conflito; mensagem = "Já existe o item \"" + r.conflitoNome + "\"." }
    }

    readonly property int tamFoto: d.item.remedio ? 130 : 180
    readonly property var categorias: [""].concat(itens.todasCategorias)
    readonly property var chavesLocais: [""].concat(Object.keys(itens.locais))
    readonly property var unidades: [""].concat(itens.unidades)
    readonly property var medidas: [""].concat(itens.tiposMedida)

    Timer { id: timerMensagem; interval: 3500; onTriggered: if (d.conflitoId === 0) d.mensagem = "" }
    Timer { id: timerApagar; interval: 3000; onTriggered: d.confirmandoApagar = false }
    Connections {
        target: itens
        function onErro(texto) { if (d.visible) d.avisar(texto, true) }
        function onDadosMudaram() { if (d.visible && d.item.id) d.item = itens.obter(d.item.id) }
    }
    FileDialog {
        id: escolherFoto
        title: "Escolher foto do item"
        nameFilters: ["Imagens (*.jpg *.jpeg *.png)"]
        onAccepted: if (itens.trocarFoto(d.item.id, selectedFile)) d.avisar("Foto trocada em todo o app.", false)
    }
    FileDialog {
        id: escolherCartela
        title: "Escolher foto da cartela"
        nameFilters: ["Imagens (*.jpg *.jpeg *.png)"]
        onAccepted: if (itens.trocarCartela(d.item.id, selectedFile)) d.avisar("Foto da cartela guardada.", false)
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Voltar"; tipo: "fantasma"; onClicked: d.voltar() }
        Text {
            text: d.mensagem
            visible: d.mensagem !== ""
            textFormat: Text.PlainText
            color: d.mensagemErro || d.conflitoId ? Tema.vencidoTexto : Tema.okTexto
            font.pixelSize: Tema.fonte
            font.bold: true
        }
        Botao { visible: d.conflitoId !== 0; texto: "Juntar os dois"; compacto: true; onClicked: d.juntar(d.item, d.conflitoId) }
        Item { Layout.fillWidth: true }
        Botao { texto: "Juntar com outro"; tipo: "suave"; onClicked: d.juntar(d.item, 0) }
        Botao {
            texto: d.confirmandoApagar ? "Apagar mesmo?" : "Apagar"
            tipo: d.confirmandoApagar ? "perigo" : "fantasma"
            enabled: !d.item.emUso
            onClicked: {
                if (d.confirmandoApagar) { if (itens.apagar(d.item.id)) d.voltar() }
                else { d.confirmandoApagar = true; timerApagar.restart() }
            }
            ToolTip.visible: hovered && d.item.emUso
            ToolTip.text: "Só dá pra apagar item que não está sendo usado"
        }
    }

    ScrollView {
        Layout.fillWidth: true
        Layout.fillHeight: true
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 18

            RowLayout {
                Layout.fillWidth: true
                spacing: 24

                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    spacing: 6
                    Rectangle {
                        Layout.preferredWidth: d.tamFoto
                        Layout.preferredHeight: d.tamFoto
                        radius: 10
                        color: "#FFF8EA"
                        border.color: Tema.papelLinha
                        MarcaItem { anchors.fill: parent; anchors.margins: 12; nome: d.item.nome || ""; foto: d.item.foto || "" }
                    }
                    RowLayout {
                        spacing: 6
                        Botao { texto: d.item.foto ? "Trocar foto" : "Escolher foto"; tipo: "suave"; compacto: true; onClicked: escolherFoto.open() }
                        Botao { texto: "Tirar"; tipo: "fantasma"; compacto: true; visible: !!d.item.foto; onClicked: itens.tirarFoto(d.item.id) }
                    }
                    Text {
                        visible: !!d.item.foto || !!d.item.remedio
                        text: (d.item.remedio ? "caixa" : "") + (d.item.remedio && d.item.foto ? "  ·  " : "")
                              + (d.item.foto ? (d.item.fotoMinha ? "foto sua" : "foto da internet") : "")
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fontePequena
                    }
                }

                // remédios: segunda foto, da cartela (B-22)
                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    visible: !!d.item.remedio
                    spacing: 6
                    Rectangle {
                        Layout.preferredWidth: d.tamFoto
                        Layout.preferredHeight: d.tamFoto
                        radius: 10
                        color: "#FFF8EA"
                        border.color: Tema.papelLinha
                        Image {
                            anchors.fill: parent
                            anchors.margins: 12
                            visible: !!d.item.fotoCartela
                            source: d.item.fotoCartela || ""
                            fillMode: Image.PreserveAspectFit
                            asynchronous: true
                            sourceSize.width: 360
                        }
                        Text {
                            anchors.centerIn: parent
                            visible: !d.item.fotoCartela
                            text: "Sem foto\nda cartela"
                            horizontalAlignment: Text.AlignHCenter
                            color: Tema.textoFraco
                            font.pixelSize: Tema.fontePequena + 1
                        }
                    }
                    RowLayout {
                        spacing: 6
                        Botao { texto: d.item.fotoCartela ? "Trocar foto" : "Escolher foto"; tipo: "suave"; compacto: true; onClicked: escolherCartela.open() }
                        Botao { texto: "Tirar"; tipo: "fantasma"; compacto: true; visible: !!d.item.fotoCartela; onClicked: itens.tirarCartela(d.item.id) }
                    }
                    Text { text: "cartela"; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena }
                }

                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    Layout.fillWidth: true
                    spacing: 8

                    Rotulo { texto: "Nome" }
                    RowLayout {
                        Layout.fillWidth: true
                        Campo { id: campoNome; Layout.fillWidth: true; onAccepted: d.renomear() }
                        Botao { texto: "Renomear"; enabled: campoNome.text.trim() !== "" && campoNome.text !== d.item.nome; onClicked: d.renomear() }
                    }

                    Rotulo { texto: "Outros nomes"; Layout.topMargin: 6 }
                    Text {
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        text: "A importação e o autocompletar também acham o item por esses nomes."
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fontePequena
                    }
                    Flow {
                        Layout.fillWidth: true
                        spacing: 6
                        Repeater {
                            model: d.item.outrosNomes || []
                            delegate: Rectangle {
                                required property var modelData
                                radius: 13
                                color: Tema.papelEscuro
                                border.color: Tema.papelLinha
                                implicitWidth: linhaNome.implicitWidth + 16
                                implicitHeight: 28
                                Row {
                                    id: linhaNome
                                    anchors.centerIn: parent
                                    spacing: 6
                                    Text { text: modelData.nome; textFormat: Text.PlainText; color: Tema.texto; font.pixelSize: Tema.fontePequena + 1 }
                                    Text { text: modelData.origem === "api" ? "(internet)" : "(antigo)"; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena }
                                    Text {
                                        text: "✕"
                                        color: Tema.textoSuave
                                        font.pixelSize: Tema.fontePequena + 1
                                        MouseArea { anchors.fill: parent; anchors.margins: -4; cursorShape: Qt.PointingHandCursor; onClicked: itens.removerNome(d.item.id, modelData.chave) }
                                    }
                                }
                            }
                        }
                        Text { visible: (d.item.outrosNomes || []).length === 0; text: "Nenhum."; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena + 1 }
                    }

                    Rotulo { texto: "Padrões (preenchem o cadastro quando você escolhe o item)"; Layout.topMargin: 6 }
                    GridLayout {
                        columns: 4
                        columnSpacing: 8
                        rowSpacing: 4
                        Rotulo { texto: "Categoria"; cor: Tema.textoFraco }
                        Rotulo { texto: "Local"; cor: Tema.textoFraco }
                        Rotulo { texto: "Unidade"; cor: Tema.textoFraco }
                        Rotulo { texto: "Tipo de medida"; cor: Tema.textoFraco }
                        Seletor { id: seletorCategoria; Layout.preferredWidth: 170; model: d.categorias.map(c => c || "—") }
                        Seletor { id: seletorLocal; Layout.preferredWidth: 170; model: d.chavesLocais.map(k => k ? itens.locais[k] : "—") }
                        Seletor { id: seletorUnidade; Layout.preferredWidth: 110; model: d.unidades.map(u => u || "—") }
                        Seletor { id: seletorMedida; Layout.preferredWidth: 130; model: d.medidas.map(m => m || "—") }
                    }
                    Botao {
                        texto: "Salvar padrões"
                        tipo: "suave"
                        compacto: true
                        onClicked: if (itens.salvarPadroes(d.item.id, d.categorias[seletorCategoria.currentIndex],
                                                           d.chavesLocais[seletorLocal.currentIndex], d.unidades[seletorUnidade.currentIndex],
                                                           d.medidas[seletorMedida.currentIndex])) d.avisar("Padrões salvos.", false)
                    }

                    // B-02: mínimo em casa, liga com a lista de compras
                    SempreTer {
                        Layout.fillWidth: true
                        item: d.item
                        onAvisar: (texto, erro) => d.avisar(texto, erro)
                    }

                    // Etapa 3: tenho sempre e pode usar no lugar
                    PodeUsar {
                        Layout.fillWidth: true
                        visible: !d.item.remedio
                        item: d.item
                        onAvisar: (texto, erro) => d.avisar(texto, erro)
                    }

                    // remédios: pra que serve (B-18)
                    Rotulo { texto: "Pra que serve (separe por vírgula)"; Layout.topMargin: 6; visible: !!d.item.remedio }
                    RowLayout {
                        Layout.fillWidth: true
                        visible: !!d.item.remedio
                        Campo {
                            id: campoEtiquetas
                            Layout.fillWidth: true
                            placeholderText: "Ex: dor de cabeça, febre"
                            onAccepted: botaoEtiquetas.clicked()
                        }
                        Botao {
                            id: botaoEtiquetas
                            texto: "Salvar"
                            tipo: "suave"
                            onClicked: if (itens.salvarEtiquetas(d.item.id, campoEtiquetas.text)) {
                                d.avisar("Pra que serve salvo.", false)
                                campoEtiquetas.text = (itens.obter(d.item.id).etiquetas || []).join(", ")
                            }
                        }
                    }
                    Text {
                        visible: !!d.item.remedio
                        Layout.fillWidth: true
                        wrapMode: Text.WordWrap
                        text: "A busca \"o que você está sentindo?\" da botica usa isso. Só um lembrete seu, não é orientação médica."
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fontePequena
                    }
                }
            }

            Rectangle { Layout.fillWidth: true; height: 1; color: Tema.papelLinha }
            Text { text: "Onde é usado"; color: Tema.texto; font.pixelSize: Tema.fonteTitulo; font.bold: true }
            Text {
                visible: !d.item.emUso
                text: "Não está sendo usado em nenhum lugar."
                color: Tema.textoFraco
                font.pixelSize: Tema.fonte
            }
            RowLayout {
                visible: !!d.item.emUso
                Layout.fillWidth: true
                spacing: 24
                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    Layout.fillWidth: true
                    spacing: 6
                    Rotulo { texto: "No estoque" }
                    Text { visible: (d.item.estoque || []).length === 0; text: "Nada em casa."; color: Tema.textoFraco; font.pixelSize: Tema.fonte }
                    Repeater {
                        model: d.item.estoque || []
                        delegate: Text {
                            required property var modelData
                            text: "• " + modelData.localNome + "  ·  " + modelData.quantidade
                                  + (modelData.validade ? "  ·  validade " + formato.dataCurta(modelData.validade) : "")
                            color: Tema.texto
                            font.pixelSize: Tema.fonte
                        }
                    }
                }
                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    Layout.fillWidth: true
                    spacing: 6
                    Rotulo { texto: "Nas receitas" }
                    Text { visible: (d.item.receitas || []).length === 0; text: "Nenhuma receita."; color: Tema.textoFraco; font.pixelSize: Tema.fonte }
                    Repeater {
                        model: d.item.receitas || []
                        delegate: Text {
                            required property var modelData
                            text: "• " + modelData.nome + "  ·  " + (modelData.tipo === "drink" ? "drink" : "comida")
                            textFormat: Text.PlainText
                            color: Tema.texto
                            font.pixelSize: Tema.fonte
                        }
                    }
                }
            }
        }
    }
}
