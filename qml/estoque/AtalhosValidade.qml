// Botões de atalho da validade (+3 dias, +1 mês...)
import QtQuick
import ".."
import "../ui"

Flow {
    id: f
    property string iso: ""
    property bool vazio: true     // campo de validade em branco
    signal escolhido(string iso)

    spacing: 6

    Repeater {
        model: [
            { t: "+3 dias", a: "d3" }, { t: "+7 dias", a: "d7" }, { t: "+15 dias", a: "d15" },
            { t: "+1 mês", a: "m1" }, { t: "+3 meses", a: "m3" }, { t: "+6 meses", a: "m6" },
            { t: "+1 ano", a: "a1" }, { t: "Sem validade", a: "" }
        ]
        delegate: Chip {
            required property var modelData
            texto: modelData.t
            ativo: modelData.a === "" ? f.vazio : f.iso === formato.atalhoValidade(modelData.a)
            onClicked: f.escolhido(modelData.a ? formato.atalhoValidade(modelData.a) : "")
        }
    }
}
