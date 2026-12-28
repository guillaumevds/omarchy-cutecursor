.pragma library

// The placeholder colors the animals are painted in, one for each part.
var roles = {
  "line": "#010101", "body": "#010102", "belly": "#010103", "paw": "#010104", "stripe": "#010105", "patch": "#010106",
  "ear": "#010107", "nose": "#010108", "eye": "#010109", "collar": "#01010a", "tip": "#01010b"
}

// A coat gives each painted part of an animal a color. Parts left out come from
// the animal's `base`, then from this one, and are otherwise the color of the body.
var base = { line: "#33262b", ear: "#ffb3b8", nose: "#e8677c", eye: "#d8f2a0" }

// Every animal's own coats, and in `theme` how to mix one from the accent color of the
// theme: a number lightens it (up to 1) or darkens it (down to -1), and parts left out
// are the accent itself.
var animals = {
  cat: {
    theme: { belly: 0.75, paw: 0.75, stripe: -0.28, tip: 0.75, line: -0.8 },
    coats: {
      ginger:  { body: "#f6a54c", belly: "#fff3e0", paw: "#fff3e0", stripe: "#d97b28", tip: "#fff3e0" },
      tabby:   { body: "#a9a4a0", belly: "#efeae4", paw: "#efeae4", stripe: "#6d6764", tip: "#6d6764", line: "#2b2829" },
      tuxedo:  { body: "#4a4a58", belly: "#ffffff", paw: "#ffffff", tip: "#ffffff", line: "#17171d", ear: "#d9909c" },
      black:   { body: "#3d3b4a", belly: "#4a4859", line: "#8683a0", ear: "#b58aa8", nose: "#d58aa8", eye: "#ffe36e" },
      white:   { body: "#fbf8f4", belly: "#ffffff", line: "#54474c", eye: "#a9dcff" },
      siamese: { body: "#f3e4cc", belly: "#fbf3e4", paw: "#6b4c3f", patch: "#a88468", tip: "#6b4c3f", ear: "#c99a8b", eye: "#8fd0ff" },
      calico:  { body: "#fffaf2", belly: "#ffffff", stripe: "#f0953d", patch: "#f0953d", tip: "#4a3f41", line: "#33262b" },
      blue:    { body: "#8b9bb0", belly: "#a3b1c4", line: "#252c38", ear: "#c4a3b4", eye: "#ffc861" }
    }
  },
  dog: {
    base: { nose: "#33282c", eye: "#c98f56" },
    theme: { belly: 0.75, paw: 0.75, stripe: -0.24, patch: -0.36, tip: 0.75, line: -0.8 },
    coats: {
      beagle:    { body: "#fff8ee", belly: "#ffffff", patch: "#b8703a", stripe: "#d9924f" },
      golden:    { body: "#f0c06c", belly: "#fff0d0", paw: "#fff0d0", patch: "#d99a3e", tip: "#fff0d0" },
      chocolate: { body: "#8f5f43", belly: "#c9966f", paw: "#c9966f", patch: "#6b4430", line: "#2a1a14" },
      dalmatian: { body: "#ffffff", patch: "#3a3842", stripe: "#3a3842" },
      husky:     { body: "#8d99ab", belly: "#ffffff", paw: "#ffffff", patch: "#5b6678", tip: "#ffffff", line: "#262c36", eye: "#8fd8ff" }
    }
  },
  panda: {
    base: { nose: "#2b2830", eye: "#ffffff" },
    theme: { body: 0.82, belly: 0.92, paw: -0.62, patch: -0.62, line: -0.8 },
    coats: {
      classic: { body: "#fdfbf7", belly: "#ffffff", paw: "#3a3842", patch: "#3a3842", line: "#24222b" },
      brown:   { body: "#f3e2cb", belly: "#fdf5e8", paw: "#8a5b3c", patch: "#8a5b3c", line: "#3b261b" }
    }
  },
  frog: {
    base: { eye: "#ffe36e" },
    theme: { belly: 0.7, paw: 0.35, stripe: -0.25, line: -0.8 },
    coats: {
      green:    { body: "#7fcf5f", belly: "#eaf7c4", paw: "#a5e07f", stripe: "#57a843", line: "#213b1d" },
      azure:    { body: "#4aa8ef", belly: "#d3ecff", paw: "#7cc6fa", stripe: "#25405f", line: "#152739" },
      treefrog: { body: "#6fd34a", belly: "#fff3d6", paw: "#ff8f3d", stripe: "#4fae36", eye: "#ff5148", line: "#213b1d" }
    }
  },
  rabbit: {
    base: { eye: "#c98f56" },
    theme: { belly: 0.8, paw: 0.75, line: -0.8 },
    coats: {
      white: { body: "#fdfaf6", belly: "#ffffff", line: "#54474c", eye: "#ff9fb0" },
      brown: { body: "#c08e63", belly: "#fbeedd", paw: "#fbeedd" },
      gray:  { body: "#a3a6b3", belly: "#f3f3f7", paw: "#f3f3f7", line: "#2a2a33" }
    }
  },
  fox: {
    base: { nose: "#33282c", eye: "#ffd37a" },
    theme: { belly: 0.82, paw: -0.6, stripe: -0.6, tip: 0.82, line: -0.8 },
    coats: {
      red:    { body: "#f0803c", belly: "#fff4e6", paw: "#4d3530", stripe: "#4d3530", tip: "#fff4e6", ear: "#ffd9bd" },
      arctic: { body: "#f6f8fb", belly: "#ffffff", line: "#4a5262", ear: "#ffd0d4", eye: "#a9dcff" },
      silver: { body: "#5a6070", belly: "#c5cbd8", paw: "#383c48", stripe: "#383c48", tip: "#ffffff", line: "#1d2028", ear: "#a4a9b8" }
    }
  },
  penguin: {
    base: { nose: "#ffab3d", eye: "#ffffff" },
    theme: { body: -0.45, belly: 0.88, paw: -0.05, nose: -0.05, line: -0.82, patch: 0.88 },
    coats: {
      classic: { body: "#3f4356", belly: "#ffffff", paw: "#ffab3d", patch: "#ffffff", line: "#1e202b" },
      emperor: { body: "#34384a", belly: "#ffffff", paw: "#4a4f63", patch: "#ffcf4a", line: "#191b24" },
      azure:   { body: "#5c8fd6", belly: "#ffffff", paw: "#ffb0a0", patch: "#ffffff", line: "#1b2c49" }
    }
  },
  duck: {
    base: { nose: "#ff9d3b", eye: "#ffffff" },
    theme: { belly: 0.5, paw: -0.3, nose: -0.3, stripe: -0.14, line: -0.8 },
    coats: {
      yellow: { body: "#ffdc55", belly: "#fff0a8", paw: "#ff9d3b", stripe: "#f7c437" },
      white:  { body: "#fffdf8", belly: "#ffffff", paw: "#ff9d3b", stripe: "#ece6da", line: "#4d4448" },
      brown:  { body: "#b98a60", belly: "#ead2b3", paw: "#ff9d3b", stripe: "#8f6643" }
    }
  },
  pig: {
    base: { nose: "#8a3f52", eye: "#ffffff" },
    theme: { belly: 0.4, paw: -0.35, patch: -0.14, ear: 0.4, nose: -0.6, line: -0.8 },
    coats: {
      pink:    { body: "#ffb5c0", belly: "#ffd3d9", paw: "#d97b8c", patch: "#ff9dad", ear: "#ffd3d9", line: "#5b2a35" },
      spotted: { body: "#ffc7c9", belly: "#ffdfe0", paw: "#6b5257", stripe: "#6b5257", patch: "#6b5257", ear: "#a88288", line: "#3d2a2e" },
      black:   { body: "#5a5560", belly: "#75707d", paw: "#3f3b45", patch: "#4a4650", ear: "#8a7f8c", nose: "#2a272f", line: "#211f26" }
    }
  },
  koala: {
    base: { nose: "#3a3540", eye: "#d9a066" },
    theme: { belly: 0.8, paw: -0.2, ear: 0.7, line: -0.8, nose: -0.68 },
    coats: {
      gray:  { body: "#a7adba", belly: "#f4f4f8", paw: "#8a909e", ear: "#f0dfe3", line: "#2b2d37" },
      brown: { body: "#b0977f", belly: "#f7ecdd", paw: "#947b64", ear: "#f3dfce", line: "#35281f" }
    }
  },
  monkey: {
    base: { nose: "#5b3a2e", eye: "#ffffff" },
    theme: { body: -0.18, belly: 0.72, paw: 0.72, ear: 0.72, line: -0.8 },
    coats: {
      brown:  { body: "#9a6440", belly: "#ffdcb5", paw: "#ffdcb5", ear: "#ffc9a0", line: "#35201a" },
      golden: { body: "#eab04e", belly: "#ffeed0", paw: "#ffeed0", ear: "#ffd9b0", line: "#3f2a18" },
      black:  { body: "#4c4856", belly: "#f3dccb", paw: "#f3dccb", ear: "#e6b9a6", line: "#1d1b22" }
    }
  },
  raccoon: {
    base: { nose: "#2b2830", eye: "#ffffff" },
    theme: { belly: 0.8, paw: -0.6, stripe: -0.6, patch: -0.6, tip: -0.6, ear: 0.7, line: -0.8 },
    coats: {
      gray:  { body: "#9a9ca8", belly: "#f6f5f8", paw: "#45434f", stripe: "#45434f", patch: "#45434f", tip: "#45434f", ear: "#e9e4ea", line: "#23222a" },
      brown: { body: "#b58d6c", belly: "#fff3e2", paw: "#5c3f30", stripe: "#5c3f30", patch: "#5c3f30", tip: "#5c3f30", ear: "#f3dcc7", line: "#2f1f18" }
    }
  },
  hamster: {
    base: { eye: "#8a5a3c" },
    theme: { belly: 0.8, paw: 0.6, stripe: -0.25, patch: -0.15, line: -0.8 },
    coats: {
      golden: { body: "#f5b45c", belly: "#fff6e6", paw: "#ffc9b8", stripe: "#cf8637", patch: "#e39c44" },
      white:  { body: "#fffaf4", belly: "#ffffff", paw: "#ffc9c4", stripe: "#e6dccf", line: "#54474c" },
      gray:   { body: "#a5a8b8", belly: "#f7f7fb", paw: "#f3bfc0", stripe: "#6f7283", patch: "#8b8ea0", line: "#2a2a33" }
    }
  }
}

function names() { return Object.keys(animals) }

function coatsOf(animal) { return ["theme"].concat(Object.keys(animals[animal].coats)) }

// ------------------------------------------------------------------ colors, "#rrggbb"

function hex(color) { return "#" + String(color).slice(-6) }  // a QML color may be "#aarrggbb"

function channel(color, i) { return parseInt(color.substr(1 + 2 * i, 2), 16) }

function mix(a, b, t) {
  var out = "#"
  for (var i = 0; i < 3; i++) {
    var value = Math.round(channel(a, i) + (channel(b, i) - channel(a, i)) * t)
    out += ("0" + value.toString(16)).slice(-2)
  }
  return out
}

function shade(color, t) { return mix(color, t < 0 ? "#000000" : "#ffffff", Math.abs(t)) }

// The color of each part of an animal in one of its coats, given those of the theme.
function palette(name, coatName, accent, foreground) {
  var animal = animals[name]
  var coat = animal.coats[coatName]
  if (!coat) {  // the theme's
    coat = { body: hex(accent) }
    for (var part in animal.theme) coat[part] = shade(hex(accent), animal.theme[part])
  }
  var own = animal.base || {}
  var colors = {}
  for (var role in roles) colors[role] = coat[role] || own[role] || base[role] || coat.body
  colors.collar = hex(coatName === "theme" ? foreground : accent)
  return colors
}

// ------------------------------------------------------------------ painting

// A drawing with its placeholders replaced by the colors of a palette.
function paint(svg, colors) {
  for (var role in roles) svg = svg.split(roles[role]).join(colors[role])
  return svg
}

// The same as arguments for dye.sh: "010101=33262b", and so on.
function dyes(colors) {
  return Object.keys(roles).map(function(role) { return roles[role].slice(1) + "=" + colors[role].slice(1) })
}
