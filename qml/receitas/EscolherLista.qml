// "Pôr o que falta na lista": escolhe em qual lista de compras entra. A última escolhida vem marcada (✓)
// e dá pra criar uma lista nova com o nome da receita.
import QtQuick
import QtQuick.Controls
import ".."

Menu {
    id: menu
    property string nomeReceita: ""
    property var opcoes: []
    property int ultima: 0
    signal escolhida(int listaId, string nome)

    function abrirEm(item) {
        opcoes = listas.abertas()
        ultima = listas.ultimaEscolhida()
        popup(item, 0, item.height)
    }

    // as listas entram em cima (o Repeater jogaria elas pro fim do menu)
    Instantiator {
        model: menu.opcoes
        delegate: MenuItem {
            required property var modelData
            objectName: "escolherLista_" + modelData.nome
            text: (modelData.id === menu.ultima ? "✓ " : "    ") + modelData.nome
            font.bold: modelData.id === menu.ultima
            onTriggered: menu.escolhida(modelData.id, modelData.nome)
        }
        onObjectAdded: (indice, objeto) => menu.insertItem(indice, objeto)
        onObjectRemoved: (indice, objeto) => menu.removeItem(objeto)
    }
    MenuSeparator {}
    MenuItem {
        objectName: "escolherListaNova"
        text: "+ Nova lista: " + listas.nomeLivre(menu.nomeReceita)
        onTriggered: {
            const nome = listas.nomeLivre(menu.nomeReceita)
            const id = listas.criar(nome)
            if (id) menu.escolhida(id, nome)
        }
    }
}
