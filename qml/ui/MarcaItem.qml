// Foto de um item ou, se não tiver, um círculo colorido com a inicial
import QtQuick
import ".."

Item {
    id: m
    property string nome: ""
    property string foto: ""
    readonly property bool temFoto: foto !== "" && img.status !== Image.Error
    readonly property var cores: ["#E9C46A", "#F4A261", "#A8C686", "#8EC5C2", "#E5989B", "#C9ADA7", "#B5A1D6"]
    readonly property color corCirculo: {
        let soma = 0
        for (let i = 0; i < nome.length; i++) soma += nome.charCodeAt(i)
        return cores[soma % cores.length]
    }

    Image {
        id: img
        anchors.fill: parent
        visible: m.temFoto
        source: m.foto
        fillMode: Image.PreserveAspectFit
        asynchronous: true
        sourceSize.width: Math.max(1, Math.ceil(m.width * 2))
        smooth: true
    }
    Rectangle {
        visible: !m.temFoto
        anchors.centerIn: parent
        width: Math.min(m.width, m.height) * 0.88
        height: width
        radius: width / 2
        color: m.corCirculo
        border.color: Qt.darker(m.corCirculo, 1.2)
        border.width: 2
        Text {
            anchors.centerIn: parent
            text: (m.nome || "?").charAt(0).toUpperCase()
            textFormat: Text.PlainText
            color: "#3A2414"
            font.pixelSize: parent.width * 0.4
            font.bold: true
        }
    }
}
