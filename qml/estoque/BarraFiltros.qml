// Busca + filtros por cor da lista de estoque
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

RowLayout {
    id: barra
    property var contagem: ({ total: 0, vencido: 0, vencendo: 0, ok: 0, conferir: 0 })
    property bool mostrarConferir: false
    property string filtro: "todos"
    property alias busca: campoBusca.text

    function limpar() { filtro = "todos"; campoBusca.text = "" }

    spacing: 6

    Campo { id: campoBusca; Layout.preferredWidth: 220; placeholderText: "Buscar…" }
    Item { Layout.preferredWidth: 6 }
    Chip { texto: "Todos (" + barra.contagem.total + ")"; ativo: barra.filtro === "todos"; onClicked: barra.filtro = "todos" }
    Chip { texto: "Vencidos (" + barra.contagem.vencido + ")"; ativo: barra.filtro === "vencido"; corAtiva: Tema.vencido; onClicked: barra.filtro = "vencido" }
    Chip { texto: "Vencendo (" + barra.contagem.vencendo + ")"; ativo: barra.filtro === "vencendo"; corAtiva: "#B07A00"; onClicked: barra.filtro = "vencendo" }
    Chip { texto: "Ok (" + barra.contagem.ok + ")"; ativo: barra.filtro === "ok"; corAtiva: Tema.ok; onClicked: barra.filtro = "ok" }
    Chip {
        visible: barra.mostrarConferir
        texto: "? Conferir (" + (barra.contagem.conferir || 0) + ")"
        ativo: barra.filtro === "conferir"
        corAtiva: Tema.semTexto
        onClicked: barra.filtro = "conferir"
    }
    Item { Layout.fillWidth: true }
}
