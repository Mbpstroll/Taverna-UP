// Cadastro rápido e edição de um item do estoque
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

Rectangle {
    id: form

    property string local: "geladeira"
    property int editandoId: 0
    property string mensagem: ""
    property bool mensagemErro: false

    signal recolher()
    signal salvo(string texto, bool edicao)
    readonly property var categoriasLocal: estoque.categorias(local)
    readonly property var chavesLocais: Object.keys(estoque.locais)
    // botica: apresentações do remédio no catálogo da CMED (500 mg, gotas...); a primeira opção é "não informar"
    property var apresentacoes: []
    readonly property bool mostraApresentacao: local === "botica" && apresentacoes.length > 0

    function atualizarApresentacoes(manter) {
        if (local !== "botica") { apresentacoes = []; return }
        let lista = itens.apresentacoes(campoNome.text)
        if (manter && lista.indexOf(manter) < 0) lista = [manter].concat(lista)
        apresentacoes = lista.length ? ["Não informar"].concat(lista) : []
        seletorApresentacao.currentIndex = manter ? Math.max(0, apresentacoes.indexOf(manter)) : 0
    }

    implicitHeight: conteudo.implicitHeight + 28
    radius: Tema.raio
    color: editandoId ? "#F3DDB8" : Tema.papelEscuro
    border.color: editandoId ? Tema.madeiraClara : Tema.papelLinha
    border.width: editandoId ? 2 : 1

    function focar() { campoNome.forceActiveFocus() }

    function limpar() {
        editandoId = 0
        campoNome.text = ""
        campoNome.fechar()
        campoQtd.text = "1"
        seletorUnidade.currentIndex = Math.max(0, estoque.unidades.indexOf("un"))
        seletorCategoria.currentIndex = 0
        seletorLocal.currentIndex = chavesLocais.indexOf(local)
        campoValidade.definir("")
        atualizarApresentacoes("")
        campoEtiquetas.text = ""
    }

    function editar(item) {
        editandoId = item.id
        campoNome.text = item.nome
        campoNome.fechar()
        campoQtd.text = formato.numero(item.quantidade)
        seletorUnidade.currentIndex = Math.max(0, estoque.unidades.indexOf(item.unidade))
        escolherCategoria(item.categoria)
        seletorLocal.currentIndex = chavesLocais.indexOf(item.local)
        campoValidade.definir(item.validade)
        atualizarApresentacoes(item.apresentacao || "")
        campoEtiquetas.text = (item.etiquetas || []).join(", ")
        focar()
    }

    // B-02: "Guardar" da lista de compras. Nome, quantidade e unidade já vêm; o foco vai pra validade
    function preencher(nome, quantidade, unidade) {
        limpar()
        campoNome.text = nome
        campoNome.fechar()
        const s = itens.sugestoes(nome, local).find(x => x.nome.toLowerCase() === nome.toLowerCase())
        if (s) aplicarConhecido(s)
        if (quantidade > 0) campoQtd.text = formato.numero(quantidade)
        if (unidade) seletorUnidade.currentIndex = Math.max(0, estoque.unidades.indexOf(unidade))
        atualizarApresentacoes("")
        campoValidade.forceActiveFocus()
    }

    // o +/− da linha mudou a quantidade do item que está sendo editado: o formulário acompanha
    function quantidadeMudou(item) {
        if (item.id === editandoId) campoQtd.text = formato.numero(item.quantidade)
    }

    function escolherCategoria(cat) {
        let i = categoriasLocal.indexOf(cat)
        if (i < 0) i = categoriasLocal.indexOf("Outros")
        seletorCategoria.currentIndex = Math.max(0, i)
    }

    // nome conhecido: preenche categoria e unidade
    function aplicarConhecido(s) {
        if (s.local === local || categoriasLocal.indexOf(s.categoria) >= 0) escolherCategoria(s.categoria)
        seletorUnidade.currentIndex = Math.max(0, estoque.unidades.indexOf(s.unidade))
    }

    function salvar() {
        if (campoNome.aceitarSeMarcada()) return
        if (campoValidade.naoEntendida) {
            avisar("Não entendi a validade. Use dd/mm/aaaa ou um dos atalhos.", true)
            campoValidade.forceActiveFocus()
            return
        }
        const nome = campoNome.text.trim()
        const ok = estoque.salvar({
            id: editandoId,
            nome: campoNome.text,
            quantidade: campoQtd.text,
            unidade: seletorUnidade.currentText,
            categoria: seletorCategoria.currentText,
            local: chavesLocais[seletorLocal.currentIndex] || local,
            validade: campoValidade.iso,
            apresentacao: mostraApresentacao && seletorApresentacao.currentIndex > 0 ? seletorApresentacao.currentText : "",
            etiquetas: local === "botica" ? campoEtiquetas.text : undefined
        })
        if (ok) {
            const edicao = editandoId !== 0
            avisar(edicao ? nome + " atualizado." : nome + " guardado!", false)
            salvo(edicao ? nome + " atualizado." : nome + " guardado!", edicao)
            limpar()
            focar()
        }
    }

    function avisar(texto, erro) {
        mensagem = texto
        mensagemErro = erro
        timerMensagem.restart()
    }

    Timer { id: timerMensagem; interval: 3200; onTriggered: form.mensagem = "" }

    // o nome mudou (digitado ou sugestão escolhida): busca as apresentações desse remédio
    Connections {
        target: campoNome
        function onTextChanged() {
            if (form.local !== "botica") return
            form.atualizarApresentacoes("")
            // remédio que já tem etiquetas: preenche o "pra que serve" (B-18)
            if (form.editandoId === 0) campoEtiquetas.text = estoque.etiquetasDe(campoNome.text)
        }
    }

    Connections {
        target: estoque
        function onErro(texto) { if (form.visible) form.avisar(texto, true) }
    }

    ColumnLayout {
        id: conteudo
        anchors.fill: parent
        anchors.margins: 14
        spacing: 10

        RowLayout {
            Layout.fillWidth: true
            Text {
                text: form.editandoId ? "Editando item" : "Guardar item novo"
                color: Tema.texto
                font.pixelSize: Tema.fonte + 1
                font.bold: true
            }
            Item { Layout.fillWidth: true }
            Text {
                text: form.mensagem
                visible: form.mensagem !== ""
                textFormat: Text.PlainText
                color: form.mensagemErro ? Tema.vencidoTexto : Tema.okTexto
                font.pixelSize: Tema.fonte
                font.bold: true
            }
            Botao {
                texto: "Recolher"
                tipo: "fantasma"
                compacto: true
                onClicked: { form.limpar(); form.recolher() }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            ColumnLayout {
                spacing: 3
                Layout.fillWidth: true
                RowLayout {
                    spacing: 6
                    Rotulo { texto: "Nome" }
                    EtiquetaNovo { visible: campoNome.novo }
                }
                CampoItem {
                    id: campoNome
                    Layout.fillWidth: true
                    local: form.local
                    onAccepted: form.salvar()
                    onReconhecido: s => { if (form.editandoId === 0) form.aplicarConhecido(s) }
                    onEscolhida: s => {
                        form.aplicarConhecido(s)
                        campoQtd.forceActiveFocus()
                        campoQtd.selectAll()
                    }
                }
            }
            ColumnLayout {
                spacing: 3
                Rotulo { texto: "Qtd." }
                Campo {
                    id: campoQtd
                    objectName: "campoQtd"
                    Layout.preferredWidth: 72
                    text: "1"
                    horizontalAlignment: Text.AlignHCenter
                    onAccepted: form.salvar()
                    validator: RegularExpressionValidator { regularExpression: /^\d{0,5}([.,]\d{0,2})?$/ }
                }
            }
            ColumnLayout {
                spacing: 3
                Rotulo { texto: "Unidade" }
                Seletor { id: seletorUnidade; Layout.preferredWidth: 112; model: estoque.unidades }
            }
            ColumnLayout {
                spacing: 3
                Rotulo { texto: "Categoria" }
                Seletor { id: seletorCategoria; Layout.preferredWidth: 170; model: form.categoriasLocal }
            }
            // validade na mesma linha; vazio = sem validade (sem atalhos: digita a data)
            ColumnLayout {
                spacing: 3
                Rotulo { texto: "Validade" }
                CampoValidade {
                    id: campoValidade
                    objectName: "campoValidade"
                    Layout.preferredWidth: 124
                    onAccepted: form.salvar()
                }
            }
        }

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            visible: form.mostraApresentacao
            Rotulo { texto: "Apresentação (opcional)" }
            Seletor {
                id: seletorApresentacao
                objectName: "seletorApresentacao"
                Layout.fillWidth: true
                model: form.apresentacoes
            }
        }

        // botica: pra que serve (B-18), vale pra todas as caixas desse remédio
        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            visible: form.local === "botica"
            Rotulo { texto: "Pra que serve (opcional, separe por vírgula)" }
            Campo {
                id: campoEtiquetas
                objectName: "campoEtiquetas"
                Layout.fillWidth: true
                placeholderText: "Ex: dor de cabeça, febre"
                onAccepted: form.salvar()
            }
            Flow {
                Layout.fillWidth: true
                spacing: 4
                visible: campoEtiquetas.activeFocus && sugestoesEtiqueta.count > 0
                Repeater {
                    id: sugestoesEtiqueta
                    model: {
                        const partes = campoEtiquetas.text.split(",")
                        const ja = partes.slice(0, -1).map(t => t.trim().toLowerCase())
                        return estoque.etiquetasUsadas(partes[partes.length - 1]).filter(e => ja.indexOf(e.toLowerCase()) < 0)
                    }
                    delegate: Chip {
                        required property string modelData
                        texto: modelData
                        onClicked: {
                            const partes = campoEtiquetas.text.split(",").slice(0, -1).map(t => t.trim()).filter(t => t)
                            partes.push(modelData)
                            campoEtiquetas.text = partes.join(", ") + ", "
                            campoEtiquetas.forceActiveFocus()
                        }
                    }
                }
            }
        }

        RowLayout {
            Layout.fillWidth: true
            spacing: 8
            Rotulo { texto: "Guardar em"; visible: form.editandoId !== 0 }
            Seletor {
                id: seletorLocal
                visible: form.editandoId !== 0
                Layout.preferredWidth: 190
                model: Object.values(estoque.locais)
            }
            Text {
                visible: form.editandoId === 0
                // o prazo aparece aqui enquanto digita a data ("Vence em 20 dias")
                text: (campoValidade.iso ? (t => t.charAt(0).toUpperCase() + t.slice(1))(formato.prazo(campoValidade.iso)) + "  ·  " : "")
                      + "Enter guarda  ·  Tab aceita a sugestão"
                color: Tema.textoFraco
                font.pixelSize: Tema.fontePequena
            }
            Item { Layout.fillWidth: true }
            Botao { texto: "Cancelar"; tipo: "suave"; visible: form.editandoId !== 0; onClicked: { form.limpar(); form.recolher() } }
            Botao {
                texto: form.editandoId ? "Salvar alteração" : "Guardar"
                enabled: campoNome.text.trim() !== ""
                onClicked: form.salvar()
            }
        }
    }
}
