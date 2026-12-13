// Campo de unidade do ingrediente: completa com a primeira unidade conhecida que começa igual
import QtQuick
import "../ui"

Campo {
    placeholderText: "unidade"
    onTextEdited: {
        if (text.length < 2) return
        const achada = receitas.unidades.find(u => u.startsWith(text.toLowerCase()))
        if (achada && achada !== text) {
            const pos = text.length
            text = achada
            select(pos, achada.length)
        }
    }
}
