// Livro de registros (janela do fundo): lista central de itens
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

Modal {
    id: ml
    property string modo: "lista"     // lista | item | juntar

    titulo: "Livro de registros"
    subtitulo: {
        const n = painel.dados.contagem.total
        return n + (n === 1 ? " item" : " itens")
    }
    width: Math.min(1000, parent ? parent.width * 0.94 : 1000)
    height: Math.min(800, parent ? parent.height * 0.92 : 800)

    function abrir() { modo = "lista"; painel.reiniciar(); open() }
    function abrirItem(id) { detalhe.carregar(id); modo = "item" }

    StackLayout {
        anchors.fill: parent
        anchors.margins: 18
        currentIndex: ["lista", "item", "juntar"].indexOf(ml.modo)

        PainelItens {
            id: painel
            onAbrir: itemId => ml.abrirItem(itemId)
        }
        DetalheItem {
            id: detalhe
            onVoltar: ml.modo = "lista"
            onJuntar: (item, outroId) => { juntar.comecar(item, outroId); ml.modo = "juntar" }
        }
        JuntarItens {
            id: juntar
            onVoltar: ml.modo = "item"
            onJuntado: itemId => ml.abrirItem(itemId)
        }
    }
}
