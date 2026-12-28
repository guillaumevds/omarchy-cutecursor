// Settings.js and Coats.js: node tests/settings.mjs
import assert from "node:assert/strict"
import fs from "node:fs"
const file = name => new URL(`../${name}`, import.meta.url)
const read = name => fs.readFileSync(file(name), "utf8")

// The scripts are QML's: leave out what only QML understands.
const load = (name, gives, imports = {}) =>
  new Function(...Object.keys(imports), read(name).replace(/^\..*$/gm, "") + `\nreturn { ${gives} }`)(...Object.values(imports))
const Coats = load("Coats.js", "roles, names, coatsOf, palette, paint, dyes")
const Settings = load("Settings.js", "defaults, sizes, pointers, read, change, parse, objection", { Coats })
const { defaults } = Settings

console.log("makes sense of whatever is in shell.json")
for (const raw of [undefined, null, {}, [], "text", 5, { size: null, volume: {}, animal: 7, pointer: "no" }])
  assert.deepEqual(Settings.read(raw), defaults, JSON.stringify(raw))
assert.deepEqual(Settings.read(defaults), defaults)
const odd = Settings.read({ size: "72", volume: " 0.5 ", transparency: 7, sound: "true", awake: 0, extra: 1 })
assert.deepEqual(odd, { ...defaults, size: 72, volume: 0.5, transparency: 0.9 })
assert.equal(Settings.read({ volume: "" }).volume, defaults.volume)
assert.equal(Settings.read({ volume: -3 }).volume, 0)
assert.equal(Settings.read({ animal: "toString" }).animal, "cat")
assert.equal(Settings.read({ animal: "dog", coat: "constructor" }).coat, "beagle")
assert.equal(Settings.read({ animal: "dog", coat: "theme" }).coat, "theme")
assert.equal(Settings.read({ coat: ["odd"] }).coat, "ginger")

console.log("understands what is typed in a terminal, and says what can be")
assert.deepEqual(["true", "false", "0.5", "72", "panda", ""].map(Settings.parse), [true, false, 0.5, 72, "panda", ""])
const accepted = [["animal", "frog"], ["coat", "ginger"], ["size", 104], ["volume", 0], ["awake", false], ["pointer", "pet"]]
for (const [key, value] of accepted) {
  assert.equal(Settings.objection(defaults, key, value), "", key)
  assert.equal(Settings.change(defaults, key, value)[key], value)
}
const refused = [["animal", "dragon"], ["coat", "beagle"], ["size", 50], ["volume", 1.5], ["volume", ""], ["transparency", 1], ["awake", "maybe"], ["pointer", 1]]
for (const [key, value] of refused) assert.match(Settings.objection(defaults, key, value), new RegExp(`^${key} can be `), key)
for (const key of ["toString", "__proto__", "constructor", "id", ""]) assert.match(Settings.objection(defaults, key, 1), /^no such setting/)

console.log("has every color of every coat")
for (const animal of Coats.names()) for (const coat of Coats.coatsOf(animal)) {
  const colors = Coats.palette(animal, coat, "#ff336699", "#ffeedd")  // QML's #aarrggbb, too
  assert.deepEqual(Object.keys(colors), Object.keys(Coats.roles))
  for (const color of Object.values(colors)) assert.match(color, /^#[0-9a-f]{6}$/, `${animal} ${coat}`)
  if (coat === "theme") assert.equal(colors.collar, "#ffeedd")
  for (const dye of Coats.dyes(colors)) assert.match(dye, /^[0-9a-f]{6}=[0-9a-f]{6}$/)
  const face = Coats.paint(read(`assets/faces/${animal}.svg`), colors)
  assert.ok(!/#0101[0-9a-f]{2}/.test(face), `${animal} ${coat} is painted all over`)
}

console.log("has a name for everything, in every language")
const strings = Object.fromEntries(fs.readdirSync(file("i18n")).map(name => [name, JSON.parse(read(`i18n/${name}`))]))
const needed = [
  ...Coats.names().map(name => `animal.${name}`),
  ...Coats.names().flatMap(Coats.coatsOf).map(coat => `coat.${coat}`),
  ...Settings.sizes.map(size => `size.${size}`),
  ...Settings.pointers.map(pointer => `pointer.${pointer}`),
  ...[...read("BarWidget.qml").matchAll(/"(tooltip\.\w+)"/g)].map(match => match[1]),
  ...[...read("BarWidget.qml").matchAll(/strings\.t\("([\w.]+)"\)/g)].map(match => match[1])
]
for (const [name, language] of Object.entries(strings)) {
  assert.deepEqual(Object.keys(language).sort(), [...new Set(needed)].sort(), name)
  assert.ok(Object.values(language).every(text => typeof text === "string" && text.trim() === text && text), name)
}
