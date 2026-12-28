// Livro de receitas do barman (drinks) ou do cozinheiro (comidas)
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Modal {
    id: mr
    property string tipo: "drink"
    property string modo: "lista"      // lista | detalhe | editor | importar | categorias | fiz
    readonly property var info: receitas.tipos[tipo] || ({})

    titulo: (info.titulo || "") + "  ·  " + (info.subtitulo || "")
    subtitulo: {
        const n = lista.dados.contagem.total
        return n === 0 ? "Nenhuma receita ainda" : n + (n === 1 ? " receita" : " receitas")
    }
    width: Math.min(1000, parent ? parent.width * 0.94 : 1000)
    height: Math.min(800, parent ? parent.height * 0.92 : 800)

    function abrir(novoTipo) {
        tipo = novoTipo
        modo = "lista"
        lista.reiniciar()
        open()
    }
    function ver(receitaId) { detalhe.carregar(receitaId); modo = "detalhe" }
    function editar(receitaId) { editor.carregar(receitaId); modo = "editor" }

    onClosed: if (modo === "editor") editor.cancelar()

    StackLayout {
        anchors.fill: parent
        anchors.margins: 18
        currentIndex: ["lista", "detalhe", "editor", "importar", "categorias", "fiz"].indexOf(mr.modo)

        PainelLista {
            id: lista
            tipo: mr.tipo
            onAbrir: receitaId => mr.ver(receitaId)
            onNova: mr.editar(0)
            onImportar: { importador.reiniciar(); mr.modo = "importar" }
            onGerenciar: mr.modo = "categorias"
        }
        DetalheReceita {
            id: detalhe
            onVoltar: mr.modo = "lista"
            onEditar: receitaId => mr.editar(receitaId)
            onFiz: receitaId => { fizReceita.carregar(receitaId, detalhe.r.nome); mr.modo = "fiz" }
        }
        EditorReceita {
            id: editor
            tipo: mr.tipo
            onSalvo: receitaId => mr.ver(receitaId)
            onCancelado: receitaId => { if (receitaId) mr.ver(receitaId); else mr.modo = "lista" }
        }
        ImportarReceitas {
            id: importador
            tipo: mr.tipo
            onVoltar: mr.modo = "lista"
            onAbrir: receitaId => mr.ver(receitaId)
        }
        GerenciarCategorias {
            id: gerenciar
            tipo: mr.tipo
            onVoltar: mr.modo = "lista"
        }
        FizReceita {
            id: fizReceita
            onVoltar: mr.modo = "detalhe"
            onFeita: n => {
                mr.ver(detalhe.r.id)   // recarrega: escondida, a receita não ouviu o estoque mudar
                detalhe.avisar("Feito! " + (n === 1 ? "1 item saiu" : n + " itens saíram") + " do estoque.")
            }
        }
    }
}
