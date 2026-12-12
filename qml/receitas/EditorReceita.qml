// Criar ou editar uma receita
import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: e
    property string tipo: "drink"
    property int receitaId: 0
    property string foto: ""            // nome do arquivo da foto atual
    property string fotoOriginal: ""    // a que estava salva antes de editar
    property string fonteNome: ""
    property string mensagem: ""
    readonly property var categorias: receitas.categorias(tipo)

    signal salvo(int receitaId)
    signal cancelado(int receitaId)

    spacing: 14

    ListModel { id: modeloIng }

    function carregar(id) {
        receitaId = id
        mensagem = ""
        modeloIng.clear()
        if (id) {
            const r = receitas.obter(id)
            campoNome.text = r.nome
            seletorCategoria.currentIndex = Math.max(0, categorias.indexOf(r.categoria))
            campoPreparo.text = r.preparo
            foto = receitas.nomeFoto(id)
            fonteNome = r.fonteNome
            for (const i of r.ingredientes)
                modeloIng.append({ quantidade: i.qtdEditavel, unidade: i.unidade, nome: i.nome })
        } else {
            campoNome.text = ""
            seletorCategoria.currentIndex = 0
            campoPreparo.text = ""
            foto = ""
            fonteNome = ""
            modeloIng.append({ quantidade: "", unidade: "", nome: "" })
        }
        fotoOriginal = foto
        campoNome.forceActiveFocus()
    }

    function salvar() {
        const ingredientes = []
        for (let i = 0; i < modeloIng.count; i++) {
            const g = modeloIng.get(i)
            ingredientes.push({ quantidade: g.quantidade, unidade: g.unidade, nome: g.nome })
        }
        const id = receitas.salvar({
            id: receitaId, tipo: tipo, nome: campoNome.text,
            categoria: seletorCategoria.currentText, preparo: campoPreparo.text,
            foto: foto, ingredientes: ingredientes
        })
        if (id) {
            fotoOriginal = foto
            salvo(id)
        }
    }

    // sai sem salvar: apaga a foto nova que não foi usada
    function cancelar() {
        if (foto && foto !== fotoOriginal) receitas.descartarFoto(foto)
        foto = fotoOriginal
        cancelado(receitaId)
    }

    function trocarFoto(nova) {
        if (foto && foto !== fotoOriginal) receitas.descartarFoto(foto)
        foto = nova
    }

    Connections {
        target: receitas
        function onErro(texto) { if (e.visible) e.mensagem = texto }
    }

    FileDialog {
        id: escolherFoto
        title: "Escolher foto da receita"
        nameFilters: ["Imagens (*.jpg *.jpeg *.png)"]
        onAccepted: {
            const nome = receitas.guardarFoto(selectedFile)
            if (nome) e.trocarFoto(nome)
        }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Cancelar"; tipo: "fantasma"; onClicked: e.cancelar() }
        Text {
            text: e.receitaId ? "Editando receita" : "Nova receita"
            color: Tema.texto
            font.pixelSize: Tema.fonte + 2
            font.bold: true
        }
        Item { Layout.fillWidth: true }
        Text { text: e.mensagem; visible: e.mensagem !== ""; color: Tema.vencidoTexto; font.pixelSize: Tema.fonte; font.bold: true }
        Botao { texto: "Salvar"; enabled: campoNome.text.trim() !== ""; onClicked: e.salvar() }
    }

    ScrollView {
        Layout.fillWidth: true
        Layout.fillHeight: true
        contentWidth: availableWidth
        clip: true

        ColumnLayout {
            width: parent.width
            spacing: 14

            RowLayout {
                Layout.fillWidth: true
                spacing: 18
                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    spacing: 6
                    Foto {
                        Layout.preferredWidth: 200
                        Layout.preferredHeight: 200
                        fonte: receitas.urlFoto(e.foto)
                    }
                    RowLayout {
                        spacing: 6
                        Botao { texto: e.foto ? "Trocar foto" : "Escolher foto"; tipo: "suave"; compacto: true; onClicked: escolherFoto.open() }
                        Botao { texto: "Tirar"; tipo: "fantasma"; compacto: true; visible: e.foto !== ""; onClicked: e.trocarFoto("") }
                    }
                    Text { text: "JPG ou PNG, até 3 MB"; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena }
                }
                ColumnLayout {
                    Layout.alignment: Qt.AlignTop
                    Layout.fillWidth: true
                    spacing: 10
                    Rotulo { texto: "Nome" }
                    Campo { id: campoNome; Layout.fillWidth: true; placeholderText: "Ex: Caipirinha" }
                    Rotulo { texto: "Categoria" }
                    Seletor { id: seletorCategoria; Layout.preferredWidth: 220; model: e.categorias }
                    Text {
                        visible: e.fonteNome !== ""
                        text: "receita: " + e.fonteNome
                        color: Tema.textoFraco
                        font.pixelSize: Tema.fontePequena
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Text { text: "Ingredientes"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true }
                Item { Layout.fillWidth: true }
                Text { text: "qtd aceita 2, 0,5 ou 1/2"; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena }
            }
            Repeater {
                model: modeloIng
                delegate: LinhaIngrediente {
                    required property int index
                    required property var model
                    Layout.fillWidth: true
                    quantidade: model.quantidade
                    unidade: model.unidade
                    nome: model.nome
                    onQuantidadeChanged: modeloIng.setProperty(index, "quantidade", quantidade)
                    onUnidadeChanged: modeloIng.setProperty(index, "unidade", unidade)
                    onNomeChanged: modeloIng.setProperty(index, "nome", nome)
                    onRemover: modeloIng.remove(index)
                }
            }
            Botao {
                texto: "+ Ingrediente"
                tipo: "suave"
                compacto: true
                onClicked: modeloIng.append({ quantidade: "", unidade: "", nome: "" })
            }

            Text { text: "Modo de preparo"; color: Tema.texto; font.pixelSize: Tema.fonte + 2; font.bold: true; Layout.topMargin: 6 }
            AreaTexto {
                id: campoPreparo
                Layout.fillWidth: true
                Layout.preferredHeight: Math.max(180, implicitHeight)
                placeholderText: "Escreva do seu jeito. Ex:\n1. Macere o limão com o açúcar\n2. Complete com gelo e cachaça"
            }
        }
    }
}
