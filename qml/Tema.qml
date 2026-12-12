pragma Singleton
import QtQuick

QtObject {
    // Fundo da janela, igual ao fundo da arte
    readonly property color fundo: "#3B372E"

    // Pergaminho (corpo dos modais)
    readonly property color papel: "#F6EAD0"
    readonly property color papelEscuro: "#EAD8B4"
    readonly property color papelLinha: "#D9C29A"

    // Madeira (cabeçalhos e bordas)
    readonly property color madeira: "#6E3D1F"
    readonly property color madeiraClara: "#8E5530"
    readonly property color madeiraTexto: "#FFF4DE"

    // Texto
    readonly property color texto: "#35210F"
    readonly property color textoSuave: "#6E4F33"
    readonly property color textoFraco: "#8C7254"

    // Ações
    readonly property color acao: "#B04E1C"
    readonly property color acaoHover: "#C65F28"
    readonly property color acaoTexto: "#FFFFFF"

    // Estados de validade
    readonly property color vencido: "#C3342A"
    readonly property color vencidoFundo: "#F7D5CF"
    readonly property color vencidoTexto: "#8E1E16"
    readonly property color vencendo: "#E2A012"
    readonly property color vencendoFundo: "#FBE7B5"
    readonly property color vencendoTexto: "#7A4E00"
    readonly property color ok: "#3F8E43"
    readonly property color okFundo: "#DCEDD3"
    readonly property color okTexto: "#255C28"
    readonly property color semFundo: "#E9DFCB"
    readonly property color semTexto: "#6E5A43"

    // Brilho do hover no cenário
    readonly property color brilho: "#FFD98A"

    readonly property int raio: 10
    readonly property int fonte: 14
    readonly property int fontePequena: 12
    readonly property int fonteTitulo: 20

    function corStatus(s) {
        return s === "vencido" ? vencido : s === "vencendo" ? vencendo : s === "ok" ? ok : textoFraco
    }
    function fundoStatus(s) {
        return s === "vencido" ? vencidoFundo : s === "vencendo" ? vencendoFundo : s === "ok" ? okFundo : semFundo
    }
    function textoStatus(s) {
        return s === "vencido" ? vencidoTexto : s === "vencendo" ? vencendoTexto : s === "ok" ? okTexto : semTexto
    }
}
