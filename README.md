# CuteCursor

A pet for your [Omarchy](https://omarchy.org) desktop. Your pointer becomes a red laser dot, and your pet does what pets do about that.

![The cat chasing the laser dot and pouncing where you click](preview.gif)

It can be a cat, dog, panda, frog, rabbit, fox, penguin, duck, pig, koala, monkey, raccoon or hamster.

![All thirteen, sitting, talking, walking, running, pouncing, tired, asleep and in the colors of a theme](preview.png)

- **Move**, and it walks or runs after the dot.
- **Click**, and it pounces on what you clicked, and says something about it if you turn its voice on. The click itself goes straight through to your app.
- **Keep it running**, and it tires: tongue out, sweating, slower and slower, until it has to sit and pant.
- **Leave it alone**, and it gets bored. It has 53 ways of dealing with that: it plays the bongos, hacks, lifts weights, blows bubble gum, moonwalks, pushes your mug off the edge, gets abducted, and so on. You see them all before any comes back. After a few minutes it falls asleep, and dreams.

![What they do when bored](docs/antics.png)

It hides while a window is fullscreen, and after you switch workspace, until you move the mouse.

## Install

```bash
omarchy plugin add https://github.com/guillaumevds/omarchy-cutecursor.git --enable
```

Needs Omarchy 4 with Hyprland's Lua configuration. The first start takes a second or two, while it is compiled on your machine. All it needs comes with Omarchy: `base-devel`, `wayland`, `librsvg`, `imagemagick` and `pipewire-audio`. Nothing is downloaded.

To update it (the shell keeps running the old version until it restarts):

```bash
omarchy plugin update guillaumevds.cutecursor
```

```bash
omarchy restart shell
```

To remove it:

```bash
omarchy plugin remove guillaumevds.cutecursor
```

Removing it gives you back the pointer you had. It leaves two folders you can delete: `~/.local/share/icons/CuteCursor` and `~/.cache/omarchy-cutecursor`. The very first version used `~/.cache/cutecursor`, which can go too.

## Settings

Click your pet in the bar. Right-click it to call your pet in or let it out, middle-click to turn its voice on or off.

| Setting | Choices |
|---|---|
| Animal | any of the thirteen; each does everything the others do, in its own way |
| Voice | on or **off**, and how loud |
| Pointer | **Laser dot**; **Only the pet**, whose nose is then the pointer; or your usual **arrow** |
| Size | **small**, medium or large |
| Transparency | from solid to barely there; **80%** to begin with |
| Coat | your theme's colors, which it follows when you change theme; or two to eight of its own, such as ginger, calico, beagle, husky, tree frog or arctic fox |

![Every coat of every animal, the theme's first](docs/coats.png)

The same from a terminal, or for a key binding:

```bash
omarchy-shell cutecursor toggle
```

```bash
omarchy-shell cutecursor mute
```

```bash
omarchy-shell cutecursor set animal panda
```

```bash
omarchy-shell cutecursor set coat theme
```

If your pet is nowhere to be seen, this tells you what is wrong, under `problem`:

```bash
omarchy-shell cutecursor status
```

## Light on its feet

Your pet is a program of about 60 KB, drawing in a window just big enough for itself. Measured on a 2013 laptop chip (4th generation Intel Core), as a share of one CPU core, and as what it adds to the memory in use:

| | CPU | Memory |
|---|---|---|
| Running flat out | 1.7% | under 1 MB |
| Awake and bored | 0.1% | under 1 MB |
| Asleep | 0.02% | under 1 MB |

Hyprland does a little extra work to put it on screen: about 0.5% while it plays and 0.3% while it sleeps. While it runs, that is lost in what moving the mouse costs anyway. Its drawings stay on disk, in `~/.cache/omarchy-cutecursor`, and only those in use are in memory, so thirteen animals cost no more than one. At rest it does not look for your pointer at all: Hyprland checks a dozen times a second, which costs next to nothing, and wakes it when something moves.

## What it touches

It runs as you, never as root, and never uses the network. This is all it reads:

- where your pointer is, and where you click: left and right clicks, by themselves or with Shift or Ctrl. The keyboard it never sees.
- where your monitors are, and whether a window is fullscreen.
- Hyprland's events, for the ones it sends itself and for reloads of the configuration. The others, which include window titles, it skips.

And this is all it changes:

| What | For how long |
|---|---|
| A few hooks inside the running Hyprland, for clicks, movement, workspaces and fullscreen. No configuration file is edited | While your pet is out |
| The pointer theme, for the laser dot, or whether the pointer shows, for "Only the pet" | While your pet is out |
| `cutecursor-….pointer` and `cutecursor-….lock` in `$XDG_RUNTIME_DIR`, one of each per running Hyprland, to remember the pointer you had | The first while the laser dot is there, the other, which is empty, until you log out |
| `~/.local/share/icons/CuteCursor`, the laser dot, 80 KB | Until you delete it |
| `~/.cache/omarchy-cutecursor`, the compiled pet and its drawings: 4 MB, or up to 19 MB for a large pet, times the square of your display scale | Until you delete it; it is made again when needed |
| Its settings, in Omarchy's `shell.json` | Until you remove the plugin |

It only makes new things, where there is nothing yet. Should there be a folder or file by one of those names already, it is used if it is certain to be CuteCursor's own, and otherwise left exactly as it is: nothing in it is changed or deleted. Nor does it use a place where others can write, or one below it. What it starts is the very file that it checked to be the pet that was built.

What it changes while it is out it puts back however it ends, also when it crashes, or the shell does, or you remove the plugin. Should even that fail, its hooks notice within 5 seconds that it is gone, and remove themselves.

## How it works

`Service.qml` starts and stops the pet and passes on the settings, which `Settings.js` keeps sensible. `BarWidget.qml` is the icon in the bar and the card with settings. `Coats.js` has the colors: every animal is drawn once, in placeholder colors, and `dye.sh` swaps those for a coat and turns the result into pixels. `pointer.sh` puts the laser dot on, and gives you back the pointer you had. `own.sh` has the rules that keep the scripts to files of their own, and `tests/own.sh` holds them to it.

`native/` is the pet itself, in C. `build.sh` compiles it on your machine, once per version.

| File | What it does |
|---|---|
| `main.c` | listens to the shell and to Hyprland, keeps time, and puts everything back at the end |
| `brain.c` | decides where the pet goes and what it does; knows nothing of the desktop, so it can be tested in simulated time |
| `screen.c` | the pet's little window, over Wayland |
| `paint.c` | paints one drawing in it: mirrored, leaning, see-through |
| `hyprland.c` | sends requests to Hyprland |
| `hypr.lua` | runs inside Hyprland while the pet is out, and reports clicks and movement |
| `voice.c`, `run.c`, `lines.c` | play a sound, run a program, and read a line at a time |
| `frames.h` | which drawing comes when; written by `tools/draw.py` |
| `protocol/` | the Wayland protocols it speaks, as published |

`tools/` draws the animals: `body.py` has the poses they share, `animals.py` what makes each of them itself, `moves.py` what they do all day, `antics.py` what they do when bored, and `draw.py` puts it all in `assets/`. `make_pointer.py` draws the laser dot, and `preview.mjs` the pictures on this page.

`sounds/` holds their voices, cut by `tools/cut_voices.py` from recordings of real animals (the koala is a slowed-down pig, the hamster a guinea pig), all CC0 or public domain: see [the credits](sounds/CREDITS.md). Everything else is original.

## Join in

- **Something new for them to do** is a few lines in `tools/antics.py`, and all of them can do it.
- **A new animal** is a class in `tools/animals.py` with its own ears, face and tail, its coats in `Coats.js`, its names in `i18n/`, and its voice in `sounds/`.
- **A language** is a file in `i18n/`.

After changing how something looks, run `tools/draw.py`. It needs only Python.

Before you share it, run the tests. They check the pet's behavior, thousands of random lives included, its parts with memory checkers on, the hooks against a stand-in for Hyprland, the scripts, the settings and the translations, and that the finished drawings match their source. It takes about half a minute, and needs `node` and `lua`:

```bash
tests/run
```

## License

MIT. The protocols in `native/protocol` have their own, equally permissive, licenses, which are in the files.
