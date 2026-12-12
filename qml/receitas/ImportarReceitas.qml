// Buscar receitas na internet e importar (só foto, nome e ingredientes)
import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: imp
    property string tipo: "drink"
    property var resultados: []
    property string estado: "inicio"     // inicio | buscando | ok | vazio | erro
    property string erro: ""
    readonly property string fonteNome: tipo === "drink" ? "TheCocktailDB" : "TheMealDB"

    signal voltar()
    signal abrir(int receitaId)

    spacing: 14

    function reiniciar() {
        resultados = []
        estado = "inicio"
        campoBusca.text = ""
        campoBusca.forceActiveFocus()
    }
    function buscar() {
        if (campoBusca.text.trim() === "") return
        estado = "buscando"
        receitas.buscarOnline(tipo, campoBusca.text)
    }

    Connections {
        target: receitas
        function onBuscaTerminada(lista) {
            if (!imp.visible) return
            imp.resultados = lista
            imp.estado = lista.length ? "ok" : "vazio"
        }
        function onBuscaFalhou(msg) {
            if (!imp.visible) return
            imp.erro = msg
            imp.estado = "erro"
        }
    }

    RowLayout {
        Layout.fillWidth: true
        spacing: 8
        Botao { texto: "← Voltar"; tipo: "fantasma"; onClicked: imp.voltar() }
        Campo {
            id: campoBusca
            Layout.fillWidth: true
            placeholderText: imp.tipo === "drink" ? "Nome em inglês, ex: mojito, margarita" : "Nome em inglês, ex: lasagne, pancakes"
            onAccepted: imp.buscar()
        }
        Botao { texto: "Buscar"; enabled: !receitas.ocupado && campoBusca.text.trim() !== ""; onClicked: imp.buscar() }
    }

    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        text: "Da internet vêm só a foto, o nome e os ingredientes, já traduzidos e com as medidas convertidas. O modo de preparo é você quem escreve depois."
        color: Tema.textoSuave
        font.pixelSize: Tema.fontePequena + 1
    }

    Item {
        Layout.fillWidth: true
        Layout.fillHeight: true

        ListView {
            id: lista
            anchors.fill: parent
            visible: imp.estado === "ok"
            clip: true
            spacing: 8
            model: imp.resultados
            boundsBehavior: Flickable.StopAtBounds
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
            delegate: ResultadoImportacao {
                required property var modelData
                required property int index
                width: ListView.view.width - 12
                previa: modelData
                onImportar: receitas.importar(imp.tipo, index)
                onVer: imp.abrir(modelData.jaImportada)
            }
        }

        Column {
            anchors.centerIn: parent
            spacing: 10
            visible: imp.estado !== "ok"
            BusyIndicator { anchors.horizontalCenter: parent.horizontalCenter; running: imp.estado === "buscando"; visible: running }
            Text {
                width: imp.width * 0.7
                horizontalAlignment: Text.AlignHCenter
                wrapMode: Text.WordWrap
                color: imp.estado === "erro" ? Tema.vencidoTexto : Tema.textoFraco
                font.pixelSize: Tema.fonte + 1
                text: imp.estado === "buscando" ? "Procurando na " + imp.fonteNome + "…"
                    : imp.estado === "vazio" ? "Nada encontrado. Tente outro nome, em inglês."
                    : imp.estado === "erro" ? imp.erro
                    : "Digite o nome de uma receita e aperte Enter."
            }
        }
    }

    RowLayout {
        Layout.fillWidth: true
        Text { text: "receitas: " + imp.fonteNome; color: Tema.textoFraco; font.pixelSize: Tema.fontePequena }
        Item { Layout.fillWidth: true }
        BusyIndicator { implicitWidth: 22; implicitHeight: 22; running: receitas.ocupado && imp.estado === "ok"; visible: running }
        Text { visible: receitas.ocupado && imp.estado === "ok"; text: "Importando…"; color: Tema.textoSuave; font.pixelSize: Tema.fontePequena }
    }
}
