// Campo de validade: barras automáticas e leitura da data feita no Python
import QtQuick
import ".."
import "../ui"

Campo {
    id: c

    property string iso: ""   // data entendida, em aaaa-mm-dd ("" = sem validade ou não entendida)
    readonly property bool naoEntendida: text.trim() !== "" && iso === ""

    placeholderText: "dd/mm/aaaa"
    maximumLength: 10

    function definir(novo) {
        iso = novo
        text = novo ? formato.dataCurta(novo) : ""
        invalido = false
    }

    onTextEdited: {
        // 20122026 vira 20/12/2026 enquanto digita
        const d = text.replace(/\D/g, "").slice(0, 8)
        let t = d.slice(0, 2)
        if (d.length > 2) t += "/" + d.slice(2, 4)
        if (d.length > 4) t += "/" + d.slice(4)
        if (t !== text) { text = t; cursorPosition = t.length }
        iso = formato.lerData(text)
        invalido = naoEntendida
    }
    onEditingFinished: if (iso) text = formato.dataCurta(iso)
}
