// Camada do cenário. Só desenha a taverna e avisa qual objeto foi clicado.
// Pra trocar a arte (ou pelo 3D no futuro), basta trocar este arquivo e a pasta assets/scene,
// mantendo o sinal objetoClicado e a propriedade estados.
import QtQuick
import ".."

Item {
    id: cena

    // dados vindos de assets/scene/hotspots.json
    property var dados: ({ width: 1, height: 1, hotspots: [] })
    // id do objeto -> { status: "vencido"|"vencendo"|"ok", contagem: n }
    property var estados: ({})

    signal objetoClicado(var hotspot)

    Image {
        id: arte
        anchors.fill: parent
        source: pastaCenario + (cena.dados.image || "taverna.png")
        fillMode: Image.PreserveAspectFit
        smooth: true
        mipmap: true
        asynchronous: false
    }

    // Bordas suaves pra imagem se misturar com o fundo da janela
    Rectangle {
        x: camada.x - 1; y: camada.y; width: 60; height: camada.height
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: Tema.fundo }
            GradientStop { position: 1; color: "transparent" }
        }
    }
    Rectangle {
        x: camada.x + camada.width - 59; y: camada.y; width: 60; height: camada.height
        gradient: Gradient {
            orientation: Gradient.Horizontal
            GradientStop { position: 0; color: "transparent" }
            GradientStop { position: 1; color: Tema.fundo }
        }
    }

    // Área exata onde a imagem foi desenhada; os contornos seguem a mesma escala
    Item {
        id: camada
        width: arte.paintedWidth
        height: arte.paintedHeight
        x: (arte.width - arte.paintedWidth) / 2
        y: (arte.height - arte.paintedHeight) / 2
        readonly property real escala: width / Math.max(1, cena.dados.width)

        Repeater {
            model: cena.dados.hotspots
            delegate: Hotspot {
                required property var modelData
                anchors.fill: parent
                info: modelData
                escala: camada.escala
                estado: cena.estados[modelData.id] ? cena.estados[modelData.id].status : "ok"
                contagem: cena.estados[modelData.id] ? cena.estados[modelData.id].contagem : 0
                onClicado: cena.objetoClicado(modelData)
            }
        }
    }
}
