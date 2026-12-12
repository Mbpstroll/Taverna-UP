import QtQuick
import QtQuick.Shapes
import ".."

Item {
    id: hs

    property var info
    property real escala: 1
    property string estado: "ok"      // vencido | vencendo | ok
    property int contagem: 0
    readonly property bool emAlerta: estado === "vencido" || estado === "vencendo"
    readonly property bool sobre: area.containsMouse

    signal clicado()

    readonly property var pontos: {
        const lista = []
        if (!info) return lista
        for (let i = 0; i < info.points.length; i++)
            lista.push(Qt.point(info.points[i][0] * escala, info.points[i][1] * escala))
        if (lista.length) lista.push(lista[0])
        return lista
    }
    readonly property color corAlerta: estado === "vencido" ? Tema.vencido : Tema.vencendo

    // Brilho de alerta (pulsa devagar)
    Shape {
        id: alerta
        anchors.fill: parent
        visible: hs.emAlerta
        preferredRendererType: Shape.CurveRenderer
        opacity: 0.55
        ShapePath {
            strokeColor: Qt.rgba(hs.corAlerta.r, hs.corAlerta.g, hs.corAlerta.b, 0.35)
            strokeWidth: 12
            fillColor: Qt.rgba(hs.corAlerta.r, hs.corAlerta.g, hs.corAlerta.b, 0.16)
            joinStyle: ShapePath.RoundJoin
            PathPolyline { path: hs.pontos }
        }
        ShapePath {
            strokeColor: hs.corAlerta
            strokeWidth: 3
            fillColor: "transparent"
            joinStyle: ShapePath.RoundJoin
            PathPolyline { path: hs.pontos }
        }
        SequentialAnimation on opacity {
            running: hs.emAlerta && !hs.sobre
            loops: Animation.Infinite
            NumberAnimation { to: 1.0; duration: 1100; easing.type: Easing.InOutSine }
            NumberAnimation { to: 0.45; duration: 1100; easing.type: Easing.InOutSine }
        }
    }

    // Brilho do hover
    Shape {
        id: forma
        anchors.fill: parent
        containsMode: Shape.FillContains
        preferredRendererType: Shape.CurveRenderer
        opacity: hs.sobre ? 1 : 0
        Behavior on opacity { NumberAnimation { duration: 140 } }
        ShapePath {
            strokeColor: Qt.rgba(1, 0.85, 0.54, 0.30)
            strokeWidth: 14
            fillColor: Qt.rgba(1, 0.86, 0.55, 0.20)
            joinStyle: ShapePath.RoundJoin
            PathPolyline { path: hs.pontos }
        }
        ShapePath {
            strokeColor: Tema.brilho
            strokeWidth: 3
            fillColor: "transparent"
            joinStyle: ShapePath.RoundJoin
            PathPolyline { path: hs.pontos }
        }
    }

    MouseArea {
        id: area
        anchors.fill: parent
        hoverEnabled: true
        containmentMask: forma
        cursorShape: Qt.PointingHandCursor
        onClicked: hs.clicado()
    }

    // Plaquinha com o nome (aparece no hover)
    Rectangle {
        id: placa
        readonly property real ax: hs.info ? hs.info.anchor[0] * hs.escala : 0
        readonly property real ay: hs.info ? hs.info.anchor[1] * hs.escala : 0
        x: Math.max(4, Math.min(hs.width - width - 4, ax - width / 2))
        y: Math.max(4, ay - height - 8)
        width: rotulo.implicitWidth + 24
        height: rotulo.implicitHeight + 12
        radius: 8
        color: Tema.madeira
        border.color: Tema.brilho
        border.width: 1.5
        opacity: hs.sobre ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: 140 } }
        Text {
            id: rotulo
            anchors.centerIn: parent
            text: {
                if (!hs.info) return ""
                let t = hs.info.label
                if (hs.info.action === "embreve") t += "  ·  em breve"
                return t
            }
            color: Tema.madeiraTexto
            font.pixelSize: Tema.fonte
            font.bold: true
        }
    }

    // Selo com a quantidade de itens em alerta
    Rectangle {
        visible: hs.emAlerta && hs.contagem > 0 && !hs.sobre
        readonly property real ax: hs.info ? hs.info.anchor[0] * hs.escala : 0
        readonly property real ay: hs.info ? hs.info.anchor[1] * hs.escala : 0
        width: Math.max(26, selo.implicitWidth + 14)
        height: 26
        radius: 13
        x: ax - width / 2
        y: Math.max(2, ay - height + 4)
        color: hs.corAlerta
        border.color: "#FFF4DE"
        border.width: 2
        Text {
            id: selo
            anchors.centerIn: parent
            text: hs.contagem
            color: hs.estado === "vencido" ? "#FFFFFF" : "#3A2400"
            font.pixelSize: 13
            font.bold: true
        }
    }
}
