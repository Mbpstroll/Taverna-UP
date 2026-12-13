// "Sempre ter em casa" de um item do livro (B-02): com um mínimo, o item entra sozinho
// na lista de compras quando o que tem em casa (somando os locais) fica abaixo dele.
import QtQuick
import QtQuick.Layouts
import ".."
import "../ui"

ColumnLayout {
    id: st
    property var item: ({})
    property var situacao: ({ ligado: false })
    signal avisar(string texto, bool erro)

    spacing: 6

    function carregar() {
        if (!item.id) return
        situacao = compras.situacao(item.id)
        campoMinimo.text = situacao.ligado ? formato.numero(situacao.minimo) : ""
        const un = situacao.unidade || item.unidade || "un"
        seletor.currentIndex = Math.max(0, estoque.unidades.indexOf(un))
    }
    onItemChanged: carregar()
    Connections {
        target: compras
        function onDadosMudaram() { if (st.visible && st.item.id) st.situacao = compras.situacao(st.item.id) }
    }

    function salvar() {
        if (!campoMinimo.text.trim()) { campoMinimo.forceActiveFocus(); return }
        if (compras.definirMinimo(item.id, campoMinimo.text, seletor.currentText)) {
            carregar()
            avisar(situacao.falta > 0 ? "Mínimo salvo. Já entrou na lista de compras." : "Mínimo salvo.", false)
        }
    }

    Rotulo { texto: "Sempre ter em casa"; Layout.topMargin: 6 }
    RowLayout {
        spacing: 6
        Text { text: "Mínimo"; color: Tema.textoSuave; font.pixelSize: Tema.fonte }
        Campo {
            id: campoMinimo
            objectName: "campoMinimo"
            Layout.preferredWidth: 70
            horizontalAlignment: Text.AlignHCenter
            placeholderText: "—"
            validator: RegularExpressionValidator { regularExpression: /^[0-9]{0,4}([.,][0-9]{0,2})?$/ }
            onAccepted: st.salvar()
        }
        Seletor { id: seletor; Layout.preferredWidth: 104; model: estoque.unidades }
        Botao { objectName: "salvarMinimo"; texto: "Salvar"; tipo: "suave"; compacto: true; onClicked: st.salvar() }
        Botao {
            visible: st.situacao.ligado === true
            texto: "Desligar"
            tipo: "fantasma"
            compacto: true
            onClicked: if (compras.definirMinimo(st.item.id, "", "")) { st.carregar(); st.avisar("Não é mais \"sempre ter em casa\".", false) }
        }
    }
    Text {
        Layout.fillWidth: true
        wrapMode: Text.WordWrap
        textFormat: Text.PlainText
        text: !st.situacao.ligado
              ? "Com um mínimo, o item entra sozinho na lista de compras quando o que tem em casa (somando os locais) ficar abaixo dele."
              : "Em casa: " + st.situacao.texto + (st.situacao.falta > 0 ? "  ·  está na lista de compras" : "  ·  tudo certo")
        color: st.situacao.ligado && st.situacao.falta > 0 ? Tema.vencendoTexto : Tema.textoFraco
        font.pixelSize: Tema.fontePequena
        font.bold: st.situacao.ligado === true
    }
}
