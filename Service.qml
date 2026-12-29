import QtQuick
import Quickshell
import Quickshell.Io
import qs.Commons as Commons
import "Coats.js" as Coats
import "Settings.js" as Settings

// Lets the pet out, and tells it what to look like. The pet itself is a small program
// of its own (native/), so the shell does nothing while it plays.
Item {
  id: root

  // Set by the shell.
  property var shell: null
  property var manifest: null

  readonly property string pluginId: "guillaumevds.cutecursor"
  readonly property string here: decodeURIComponent(String(Qt.resolvedUrl(".")).replace(/^file:\/\//, "")).replace(/\/$/, "")

  // ------------------------------------------------------------- settings

  // The widget's own entry in shell.json. The bar hands it to the widget, which
  // passes it on here (adopt); the shell's copy is only good for starting up,
  // as it can trail the file by one change.
  property var entry: null
  readonly property var settings: Settings.read(entry)

  function findEntry(config) {
    const layout = config && config.layout ? config.layout : {}
    for (const section in layout) {
      const entries = Array.isArray(layout[section]) ? layout[section] : []
      const found = entries.find(function(entry) { return entry && entry.id === pluginId })
      if (found) return found
    }
    return null
  }

  function adopt(next) {
    if (JSON.stringify(next) !== JSON.stringify(entry)) entry = next
  }

  function set(key, value) {
    if (!shell) return
    entry = Object.assign({}, entry, Settings.change(settings, key, value), { id: pluginId })
    shell.updateEntryInline(pluginId, entry)
  }

  // ------------------------------------------------------------- running programs

  // The end of what a program says, however much that is: it is cut as it comes in, so
  // the shell never holds more.
  component Words: SplitParser {
    property int most: 1000
    property string text: ""
    splitMarker: ""
    onRead: function(more) { text = (text + more.slice(-most)).slice(-most) }
  }

  // Ends a program, and all that it started, if it isn't done after so many seconds.
  function within(seconds, command) { return ["timeout", "-k", "5", String(seconds)].concat(command) }
  function why(code, words) { return code === 124 || code === 137 ? "it took too long. " + words : words }

  // ------------------------------------------------------------- letting it out

  readonly property bool wanted: ready && settings.awake
  property bool ready: false
  property string problem: ""  // why there is no pet to be seen, if so

  // A beat after loading: by then the bar has handed over the settings.
  Timer {
    interval: 400
    running: root.shell !== null
    onTriggered: {
      if (!root.entry) root.entry = root.findEntry(root.shell.barConfig)
      root.ready = true
    }
  }

  onWantedChanged: {
    problem = ""
    falls = 0
    comeBack.stop()
    if (wanted) build()
    else if (pet.running) {
      pet.dismissed = true
      pet.running = false
    }
  }

  // Looks every time, as the cache may have been cleared; it is quick when there is nothing to do.
  function build() {
    if (!pet.running) builder.running = true  // if it is still on its way in, that comes first
  }

  Process {
    id: builder
    command: root.within(120, [root.here + "/native/build.sh"])
    onStarted: complaints.text = ""
    stderr: Words { id: complaints }
    onExited: function(code) {
      if (code !== 0) root.fail("could not build it: " + root.why(code, complaints.text))
      else if (root.wanted) pet.running = true
    }
  }

  Process {
    id: pet
    property bool dismissed: false
    command: [root.here + "/native/build.sh", "start", root.here]
    stdinEnabled: true
    onStarted: {
      lastWords.text = ""
      root.remarks = 0
      steady.restart()
      root.tell("pointer " + root.settings.pointer)
      root.tell("volume " + root.loudness)
      root.tell("voice " + root.settings.animal)
      root.fade(root.settings.transparency)
      root.draw()
    }
    onRunningChanged: {
      if (running) return
      steady.stop()
      // Called back while on its way in? Should it have fallen over, it gets up again,
      // but a little later each time, and not forever.
      if (root.wanted && dismissed) root.build()
      else if (root.wanted && root.falls < 5) {
        comeBack.interval = 10000 * Math.pow(2, root.falls++)
        comeBack.restart()
        root.fail("it stopped, and will be back in a moment. " + lastWords.text)
      } else if (root.wanted) root.fail("it keeps stopping. Call it in and let it out to try again. " + lastWords.text)
      dismissed = false
    }
    stderr: Words {
      id: lastWords
      onRead: function(more) { if (root.remarks++ < 20) console.warn("CuteCursor:", more.slice(-most).trim()) }
    }
  }

  property int remarks: 0  // of this one, in the log
  property int falls: 0  // in a row
  Timer {
    id: comeBack
    onTriggered: if (root.wanted) root.build()
  }
  Timer {
    id: steady  // on its feet for a minute, it starts with a clean slate
    interval: 60000
    onTriggered: root.falls = 0
  }

  function fail(why) {
    problem = why.trim()
    console.warn("CuteCursor:", problem)
  }

  // ------------------------------------------------------------- telling it things

  function tell(line) { if (pet.running) pet.write(line + "\n") }
  function speak() { tell("speak") }
  function fade(much) { tell("transparency " + much.toFixed(2)) }

  readonly property string loudness: settings.sound ? settings.volume.toFixed(2) : "0"
  readonly property string voice: settings.animal
  readonly property string pointer: settings.pointer
  readonly property real transparency: settings.transparency
  onLoudnessChanged: tell("volume " + loudness)
  onVoiceChanged: tell("voice " + voice)
  onPointerChanged: tell("pointer " + pointer)
  onTransparencyChanged: fade(transparency)

  // ------------------------------------------------------------- drawing it

  // For the sharpest screen; the others scale it down.
  readonly property real sharpness: {
    let most = 1
    for (let i = 0; i < Quickshell.screens.length; i++) most = Math.max(most, Quickshell.screens[i].devicePixelRatio || 1)
    return most
  }
  readonly property int cell: Math.round(settings.size * sharpness)
  readonly property var colors: Coats.palette(settings.animal, settings.coat, Commons.Color.accent, Commons.Color.foreground)
  readonly property string look: [settings.animal, cell].concat(Coats.dyes(colors)).join(" ")
  onLookChanged: if (pet.running) draw()

  function draw() {
    if (painter.running) { painter.again = true; return }
    painter.size = settings.size
    painter.cell = cell
    painter.command = within(60, [here + "/dye.sh"].concat(look.split(" ")))
    painter.running = true
  }

  Process {
    id: painter
    property int size: 0
    property int cell: 0
    property bool again: false  // the look changed in the meantime
    onStarted: sheet.text = spills.text = ""
    stdout: Words { id: sheet; most: 4500 }  // a path and then some
    stderr: Words { id: spills }
    onExited: function(code) {
      if (again) {
        again = false
        Qt.callLater(root.draw)
      } else if (code !== 0 || !/^\/[^\n]+\.bgra$/.test(sheet.text) || sheet.text.length >= sheet.most) root.fail("could not draw it: " + root.why(code, spills.text))
      else {
        if (pet.running) root.problem = ""
        root.tell("look " + size + " " + cell + " " + sheet.text)
      }
    }
  }

  // ------------------------------------------------------------- commands

  // omarchy-shell cutecursor toggle, and so on; handy for key bindings.
  IpcHandler {
    target: "cutecursor"
    function toggle(): string { root.set("awake", !root.settings.awake); return root.settings.awake ? "awake" : "asleep" }
    function mute(): string { root.set("sound", !root.settings.sound); return root.settings.sound ? "sound on" : "sound off" }
    function set(key: string, value: string): string {
      const meant = Settings.parse(value)
      const objection = Settings.objection(root.settings, key, meant)
      if (objection) return objection
      root.set(key, meant)
      return JSON.stringify(root.settings)
    }
    function status(): string { return JSON.stringify(Object.assign({ problem: root.problem }, root.settings)) }
  }
}
