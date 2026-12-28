import QtQuick
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui
import "Coats.js" as Coats
import "Settings.js" as Settings

// The pet's place in the bar, and its settings: they open on a click.
BarWidget {
  id: root
  moduleName: "guillaumevds.cutecursor"
  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight

  readonly property var service: bar && bar.shell ? bar.shell.serviceFor(moduleName) : null
  readonly property var current: service ? service.settings : Settings.read(settings)
  readonly property bool troubled: !!service && service.problem !== ""

  // The settings as the bar has them. The service does all the work with them.
  onSettingsChanged: if (service) service.adopt(settings)
  onServiceChanged: if (service) service.adopt(settings)
  function set(key, value) { if (service) service.set(key, value) }

  property bool popupOpen: false
  property bool seen: false  // opened before, so its pictures are worth loading
  onPopupOpenChanged: if (popupOpen) seen = true
  function close() { popupOpen = false }

  // Those without an icon of their own get a paw.
  readonly property var icons: ({
    cat: "󰄛", dog: "󰩃", panda: "󰏚", frog: "\u{EDF8}", rabbit: "󰤇", penguin: "󰻀",
    duck: "󰇥", pig: "󰐁", koala: "󱜿", hamster: "󱌧"
  })

  Commons.Translations { id: strings; directory: Qt.resolvedUrl("i18n") }

  function palette(animal, coat) {
    return Coats.palette(animal, coat, Commons.Color.accent, Commons.Color.foreground)
  }

  WidgetButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: root.icons[root.current.animal] || "󰏩"
    dimmed: !root.current.awake
    active: root.troubled
    tooltipText: strings.t(root.troubled ? "tooltip.trouble" : root.current.awake ? "tooltip.awake" : "tooltip.asleep")
    onPressed: function(mouseButton) {
      if (mouseButton === Qt.RightButton) root.set("awake", !root.current.awake)
      else if (mouseButton === Qt.MiddleButton) root.set("sound", !root.current.sound)
      else root.popupOpen = !root.popupOpen
    }
  }

  // A drawing of an animal in one of its coats, or only its head.
  component Portrait: Image {
    id: portrait
    required property string animal
    required property string coat
    property bool headOnly: false

    fillMode: Image.PreserveAspectFit
    sourceSize: Qt.size(width * 2, height * 2)
    source: {
      let svg = drawing.path ? drawing.text() : ""
      if (!svg) return ""
      if (headOnly) svg = svg.replace(/viewBox="[^"]*"/, 'viewBox="19 -2 62 62"')
      return "data:image/svg+xml;utf8," + encodeURIComponent(Coats.paint(svg, root.palette(animal, coat)))
    }

    FileView {
      id: drawing
      path: root.seen && root.service ? root.service.here + "/assets/faces/" + portrait.animal + ".svg" : ""
      blockLoading: true
    }
  }

  // A part of a coat's swatch.
  component Patch: Rectangle {
    anchors.horizontalCenter: parent.horizontalCenter
    radius: height / 2
  }

  PopupCard {
    id: popup
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.popupOpen
    contentWidth: popup.fittedContentWidth(Style.space(330))
    contentHeight: popup.fittedContentHeight(column.implicitHeight)

    Column {
      id: column
      width: parent.width
      spacing: Style.space(10)

      // ----------------------------------------------------------- animal

      PanelSectionHeader { text: strings.t("animal." + (pets.pointed || root.current.animal)) }

      // Everyone, in the coat they would come in.
      Grid {
        id: pets
        property string pointed: ""  // the one under the mouse
        readonly property real side: (parent.width - spacing * (columns - 1)) / columns
        columns: 7
        spacing: Style.space(4)

        Repeater {
          model: root.seen ? Coats.names() : []

          Rectangle {
            id: pet
            required property string modelData
            readonly property bool chosen: root.current.animal === modelData
            readonly property bool pointed: pets.pointed === modelData
            width: pets.side
            height: width
            radius: Style.space(6)
            color: chosen || pointed ? Qt.alpha(Commons.Color.popups.text, chosen ? 0.16 : 0.08) : "transparent"
            border.width: chosen ? Style.space(2) : 0
            border.color: Commons.Color.accent

            Portrait {
              anchors { fill: parent; margins: Style.space(3) }
              animal: pet.modelData
              coat: pet.chosen || root.current.coat === "theme" ? root.current.coat : Coats.coatsOf(animal)[1]
              headOnly: true
            }
            MouseArea {
              anchors.fill: parent
              hoverEnabled: true
              cursorShape: Qt.PointingHandCursor
              onEntered: pets.pointed = pet.modelData
              onExited: if (pet.pointed) pets.pointed = ""
              onClicked: root.set("animal", pet.modelData)
            }
          }
        }
      }

      // ----------------------------------------------------------- out, and heard

      Toggle {
        width: parent.width
        label: strings.t("awake")
        description: strings.t("awake.about")
        checked: root.current.awake
        onClicked: root.set("awake", !root.current.awake)
      }

      Toggle {
        width: parent.width
        label: strings.t("sound")
        description: strings.t("sound.about")
        checked: root.current.sound
        onClicked: root.set("sound", !root.current.sound)
      }

      PanelSlider {
        width: parent.width
        bar: root.bar
        visible: root.current.sound
        value: root.current.volume
        onReleased: function(value) {
          root.set("volume", Math.round(value * 20) / 20)
          if (root.service) root.service.speak()
        }
      }

      // ----------------------------------------------------------- pointer, size and transparency

      PanelSectionHeader { text: strings.t("pointer") }

      ButtonGroup {
        value: root.current.pointer
        options: Settings.pointers.map(function(name) { return { value: name, label: strings.t("pointer." + name) } })
        onChanged: function(value) { root.set("pointer", value) }
      }

      PanelSectionHeader { text: strings.t("size") }

      ButtonGroup {
        value: String(root.current.size)
        options: Settings.sizes.map(function(size) { return { value: String(size), label: strings.t("size." + size) } })
        onChanged: function(value) { root.set("size", Number(value)) }
      }

      PanelSectionHeader { text: strings.t("transparency").arg(Commons.I18n.formatNumber(Math.round(fader.liveValue * 100))) }

      // The pet itself is under this card, so its portrait shows what it will look like.
      Row {
        width: parent.width
        spacing: Style.space(12)

        PanelSlider {
          id: fader
          width: parent.width - likeness.width - parent.spacing
          anchors.verticalCenter: parent.verticalCenter
          bar: root.bar
          maximum: Settings.mostTransparent
          value: root.current.transparency
          onMoved: function(value) { if (root.service) root.service.fade(value) }
          onReleased: function(value) { root.set("transparency", Math.round(value * 20) / 20) }
        }

        Portrait {
          id: likeness
          width: Style.space(48)
          height: Style.space(54)
          opacity: 1 - fader.liveValue
          animal: root.current.animal
          coat: root.current.coat
        }
      }

      // ----------------------------------------------------------- coat

      PanelSectionHeader { text: strings.t("coat") }

      // Each coat as a little swatch: its body, with its stripes and belly on it.
      Grid {
        columns: 9
        spacing: Style.space(6)

        Repeater {
          model: root.seen ? Coats.coatsOf(root.current.animal) : []

          Rectangle {
            id: swatch
            required property string modelData
            readonly property var colors: root.palette(root.current.animal, modelData)
            readonly property bool chosen: root.current.coat === modelData
            width: Style.space(28)
            height: width
            radius: width / 2
            color: colors.body
            border.width: chosen ? Style.space(3) : 1
            border.color: chosen ? Commons.Color.popups.text : colors.line

            Patch {
              y: parent.height * 0.18
              width: parent.width * 0.4
              height: parent.height * 0.2
              color: swatch.colors.stripe !== swatch.colors.body ? swatch.colors.stripe : swatch.colors.patch
            }
            Patch {
              y: parent.height * 0.52
              width: parent.width * 0.42
              height: parent.height * 0.3
              color: swatch.colors.belly
            }
            MouseArea {
              anchors.fill: parent
              cursorShape: Qt.PointingHandCursor
              onClicked: root.set("coat", swatch.modelData)
            }
          }
        }
      }

      Text {
        textFormat: Text.PlainText
        text: strings.t("coat." + root.current.coat)
        color: Commons.Color.popups.text
        opacity: 0.7
        font.family: Style.font.family
        font.pixelSize: Style.font.caption
      }
    }
  }
}
