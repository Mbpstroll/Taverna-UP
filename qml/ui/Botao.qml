import QtQuick
import QtQuick.Controls
import ".."

AbstractButton {
    id: b
    property string texto: ""
    property string tipo: "acao"   // acao | suave | madeira | perigo | fantasma
    property bool compacto: false
    implicitHeight: compacto ? 30 : 38
    implicitWidth: Math.max(implicitHeight, rotulo.implicitWidth + (compacto ? 18 : 28))
    hoverEnabled: true
    focusPolicy: Qt.TabFocus

    function invisivel(cor) { return Qt.rgba(cor.r, cor.g, cor.b, 0) }

    readonly property color corFundo: {
        if (!enabled) return Tema.papelEscuro
        switch (tipo) {
        case "acao": return hovered ? Tema.acaoHover : Tema.acao
        // "invisível" é a mesma cor do destaque com transparência total: "transparent" puro é preto invisível,
        // e a animação passava por um cinza escuro (o botão piscava ao passar o mouse)
        case "madeira": return hovered ? Tema.madeiraClara : invisivel(Tema.madeiraClara)
        case "perigo": return hovered ? "#D2463B" : Tema.vencido
        // destaque mais escuro que as linhas (papelEscuro), senão some em cima delas
        case "fantasma": return hovered ? Tema.papelLinha : invisivel(Tema.papelLinha)
        default: return hovered ? Tema.papelLinha : Tema.papelEscuro
        }
    }
    readonly property color corTexto: {
        if (!enabled) return Tema.textoFraco
        switch (tipo) {
        case "acao": case "perigo": return Tema.acaoTexto
        case "madeira": return Tema.madeiraTexto
        default: return Tema.texto
        }
    }

    background: Rectangle {
        radius: 8
        color: b.corFundo
        border.width: b.visualFocus ? 2 : 0
        border.color: Tema.madeira
        Behavior on color { ColorAnimation { duration: 90 } }
    }
    contentItem: Text {
        id: rotulo
        text: b.texto
        color: b.corTexto
        font.pixelSize: b.compacto ? Tema.fontePequena + 1 : Tema.fonte
        font.bold: b.tipo === "acao" || b.tipo === "perigo"
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }
}
