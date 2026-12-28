// preview.png and the pictures in docs/, made from the sheets (needs rsvg-convert and xz):
//   node tools/preview.mjs animals out.png [accent foreground]   everyone, in a coat of its own and the theme's
//   node tools/preview.mjs coats out.png [accent foreground]     every coat of every animal
//   node tools/preview.mjs antics out.png [animal]               a moment of everything they do when bored
import fs from "node:fs"
import path from "node:path"
import { fileURLToPath } from "node:url"
import { execFileSync } from "node:child_process"

const CELL = 100  // units; see tools/body.py
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const read = file => fs.readFileSync(path.join(root, file), "utf8")
const Coats = new Function(read("Coats.js").replace(".pragma library", "") + "\nreturn { names, coatsOf, palette, paint }")()
const { anims } = JSON.parse(read("tools/frames.json"))

const sheets = {}
function cellsOf(animal) {
  return sheets[animal] ??= execFileSync("xz", ["-dc", path.join(root, `assets/${animal}.svg.xz`)], { maxBuffer: 1e8 })
    .toString().match(/^<svg x="\d+".*$/gm)
}

// A moment of an animation, "yawn:3" for step 3 of its yawn, at a place in the picture.
function draw(animal, moment, coat, column, row, accent = "#7aa2f7", foreground = "#c0caf5") {
  const [anim, step] = moment.split(":")
  const [cell] = anims[anim].steps[step]
  const drawing = cellsOf(animal)[cell].replace(/x="\d+" y="\d+"/, `x="${column * CELL}" y="${row * CELL}"`)
  return Coats.paint(drawing, Coats.palette(animal, coat, accent, foreground))
}

const POSES = ["idle:0", "meow:1", "walk:1", "run:0", "jump:1", "tired:1", "sleep:3"]
const ANTICS = `look:1 sigh:1 yawn:3 lick:0 scratch:0 stretch:2 blep:4 peekaboo:3 fly:8 butterfly:4 rodent:5 yarn:12
  juggle:1 bongo:0 guitar:16 dance:1 hula:2 paint:7 read:11 weights:8 boxing:1 meditate:3 hacker:0 selfie:2 toaster:7
  roomba:0 skate:0 coffee:7 gum:10 fish:5 popcorn:1 hungry:9 fishbowl:7 cool:6 ghost:12 bag:15 magic:10 mirror:2
  moonwalk:0 rain:23 balloon:2 cucumber:5 hairball:8 liquid:4 headstand:1 ufo:5 fishing:15 knead:1 roll:0 mug:4 box:5
  spin:43 zoomies:0 dream_fish:0 snot:2`.split(/\s+/)

// Each gives its drawings, and how many columns and rows they take.
const pictures = {
  animals(...theme) {
    const names = Coats.names()
    const art = names.flatMap((animal, column) => [
      ...POSES.map((pose, row) => draw(animal, pose, Coats.coatsOf(animal)[1], column, row)),
      draw(animal, "idle:0", "theme", column, POSES.length, ...theme)
    ])
    return [art, names.length, POSES.length + 1]
  },
  coats(...theme) {
    const columns = 9, art = []
    let column = 0, row = 0
    for (const animal of Coats.names()) {
      const coats = Coats.coatsOf(animal)
      if (column + coats.length > columns) { column = 0; row++ }
      for (const coat of coats) art.push(draw(animal, "idle:0", coat, column++, row, ...theme))
    }
    return [art, columns, row + 1]
  },
  antics(only) {
    const columns = 11, everyone = Coats.names()
    const art = ANTICS.map((moment, i) => {
      const animal = only || everyone[i * 5 % everyone.length]
      return draw(animal, moment, Coats.coatsOf(animal)[1], i % columns, Math.floor(i / columns))
    })
    return [art, columns, Math.ceil(ANTICS.length / columns)]
  }
}

const [what, out, ...more] = process.argv.slice(2)
if (!pictures[what] || !out) {
  console.error("Usage: node tools/preview.mjs animals|coats|antics out.png [accent foreground | animal]")
  process.exit(1)
}
const [art, columns, rows] = pictures[what](...more)
const w = columns * CELL, h = rows * CELL
const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}">
<rect width="${w}" height="${h}" fill="#2a2e42"/>
${art.join("\n")}
</svg>`
execFileSync("rsvg-convert", ["-w", String(Math.round(w * 1.3)), "-o", out], { input: svg })
