.pragma library
.import "Coats.js" as Coats

// What can be set, and what it is to begin with.
var defaults = {
  animal: "cat", coat: "theme", size: 48, transparency: 0.8,
  pointer: "laser", awake: true, sound: false, volume: 0.4
}
var sizes = [48, 72, 104]
var pointers = ["laser", "pet", "arrow"]
var mostTransparent = 0.9  // or it would be lost

function oneOf(choices, value, fallback) { return choices.indexOf(value) !== -1 ? value : fallback }

// A number, also when it is written as text; NaN for anything else.
function number(value) {
  var written = typeof value === "string" && value.trim() !== ""
  return typeof value === "number" || written ? Number(value) : NaN
}

function upTo(most, value, fallback) {
  var n = number(value)
  return isFinite(n) ? Math.max(0, Math.min(most, n)) : fallback
}

// Settings come from shell.json, which people edit by hand: take only what makes sense.
function read(raw) {
  var s = raw || {}
  var animal = oneOf(Coats.names(), s.animal, defaults.animal)
  var coats = Coats.coatsOf(animal)
  return {
    animal: animal,
    coat: oneOf(coats, s.coat, s.coat ? coats[1] : defaults.coat),  // another animal's? Then its usual one.
    size: oneOf(sizes, number(s.size), defaults.size),
    transparency: upTo(mostTransparent, s.transparency, defaults.transparency),
    pointer: oneOf(pointers, s.pointer, defaults.pointer),
    awake: s.awake !== false,
    sound: s.sound === true,
    volume: upTo(1, s.volume, defaults.volume)
  }
}

// The settings with one of them changed. Whatever makes no sense stays out.
function change(settings, key, value) {
  var next = Object.assign({}, settings)
  next[key] = value
  return read(next)
}

// ------------------------------------------------------------------ typed in a terminal

// What a word stands for: true, 0.5 or "panda".
function parse(word) {
  if (word === "true" || word === "false") return word === "true"
  return isNaN(number(word)) ? word : number(word)
}

// Why a setting can't be this value, or "" if it can.
function objection(settings, key, value) {
  if (Object.keys(defaults).indexOf(key) === -1) return "no such setting; there is " + Object.keys(defaults).join(", ")
  if (change(settings, key, value)[key] === value) return ""
  var choices = {
    animal: Coats.names(), coat: Coats.coatsOf(settings.animal), size: sizes, pointer: pointers,
    transparency: ["0 to " + mostTransparent], volume: ["0 to 1"]
  }
  return key + " can be " + (choices[key] || [true, false]).join(", ")
}
