#!/usr/bin/env python3
"""Draws every frame of every animal, one SVG sheet each: assets/<animal>.svg.xz.

    tools/draw.py [folder]    writes it all there, rather than in the plugin itself

Only needed to change the artwork; the plugin ships the finished sheets. Each part
of an animal is painted in a placeholder color (`roles` in Coats.js), which dye.sh
swaps for the chosen coat before turning the sheet into pixels. That gives every
coat, and one that follows the Omarchy theme, from a single file.

The parts of the animals and their poses are in body.py, how the animals differ in
animals.py, what they do all day in moves.py, and when bored in antics.py. Also
written: assets/faces/<animal>.svg for the settings, native/frames.h with the timing,
and the same in tools/frames.json for tools/preview.mjs.
"""

import json
import lzma
import os
import runpy
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat
from typing import NamedTuple

import body
from animals import animals
from body import CELL, COLS, ROOT, sit
from moves import MOVES

XZ = 9 | lzma.PRESET_EXTREME


class Animation(NamedTuple):
    name: str
    kind: str  # "move", or what sort of antic: "calm", "silly" or "asleep"
    frames: list  # of (drawing, milliseconds)
    loop: bool = False
    path: str = "STAY"  # how it moves the animal; see `ride` in native/brain.c
    during: tuple = (0, 0)  # from and to, in milliseconds


# ------------------------------------------------------------------ filming


def film(name):
    """Every animation of one animal."""
    body.A = animals[name]()
    moves = {}
    for move, (ms, loop, count, frame) in MOVES.items():
        moves[move] = Animation(move, "move", [(frame(i), ms) for i in range(count)], loop)
    # This file draws as it is read, so it is read again for every animal.
    antics = runpy.run_path(f"{ROOT}/tools/antics.py")["antics"]
    return [*moves.values(), *(unroll(antic, moves) for antic in antics)]


def unroll(antic, moves):
    """An antic with the moves in it written out, and its path timed in milliseconds."""
    frames, starts, path_during = [], [], (0, 0)
    clock = 0
    for drawing, ms in antic["frames"]:
        starts.append(clock)
        played = [(drawing, ms)]
        if drawing in moves:  # (the name of a move, how many times)
            played = moves[drawing].frames * ms
        frames += played
        clock += sum(ms for _, ms in played)
        if drawing == antic["during"]:
            path_during = (starts[-1], clock)
    if isinstance(antic["during"], tuple):  # (first frame, the one after the last)
        path_during = tuple([*starts, clock][i] for i in antic["during"])
    return Animation(antic["name"], antic["kind"], frames, False, antic["path"] or "STAY", path_during)


# ------------------------------------------------------------------ laying out


def lay_out(animations):
    """Which cell of the sheet each frame is in. A drawing used twice is stored once."""
    cells = {}
    return [cells.setdefault(drawing, len(cells)) for a in animations for drawing, _ in a.frames]


def cells_of(animations, layout):
    """An animal's drawings in the order of the cells."""
    drawings = {}
    frames = (drawing for a in animations for drawing, _ in a.frames)
    for cell, drawing in zip(layout, frames, strict=True):
        drawings.setdefault(cell, drawing)
    return [drawings[cell] for cell in range(len(drawings))]


def timing(animations):
    """All there is to an animal's animations but the drawings: this is the same for all."""
    return [a._replace(frames=[ms for _, ms in a.frames]) for a in animations]


# ------------------------------------------------------------------ writing


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with lzma.open(path, "wt", preset=XZ) if path.endswith(".xz") else open(path, "w") as out:
        out.write(text)


def sheet(drawings):
    w, h = COLS * CELL, -(-len(drawings) // COLS) * CELL
    cells = []
    for n, drawing in enumerate(drawings):
        x, y = n % COLS * CELL, n // COLS * CELL
        # A touch smaller than its cell, so nothing leaks into its neighbor.
        drawing = f'<g transform="translate(4 7) scale(0.92)">{drawing}</g>'
        cells.append(f'<svg x="{x}" y="{y}" width="{CELL}" height="{CELL}">{drawing}</svg>\n')
    opening = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
    return opening + "".join(cells) + "</svg>\n"


def face():
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="16 -2 84 96">{sit(0)}</svg>\n'


FRAMES_H = """\
// Written by tools/draw.py. Do not edit.
#pragma once
#include <stdbool.h>

enum {{ {names}, ANIMS }};
enum {{ CELLS = {cells} }};
enum {{ STAY, SPIN, ZOOM, RIDE, BACK, FLOAT, BALLOON, SCARE }};

// What it does when bored: small habits, silly things, and in its sleep.
#define CALM {calm}
#define SILLY {silly}
#define ASLEEP {asleep}

// An animation is n steps, each a cell of the sheet and how long it shows. A path
// moves the animal as well, between two moments.
typedef struct {{ short cell, ms; }} Step;
typedef struct {{ short at, n; int ms; bool loop; int path, from, to; }} Anim;
static const Anim anims[ANIMS] = {{
{anims}
}};
static const Step steps[] = {{
{steps}
}};
"""


def c_name(animation):
    return "A_" + animation.name.upper()


def frames_h(animations, layout):
    anims, at = [], 0
    for a in animations:
        ms, loop = sum(ms for _, ms in a.frames), str(a.loop).lower()
        fields = f"{at}, {len(a.frames)}, {ms}, {loop}, {a.path}, {a.during[0]}, {a.during[1]}"
        anims.append(f"  {{ {fields} }}  /* {a.name} */")
        at += len(a.frames)
    times = [ms for a in animations for _, ms in a.frames]
    steps = [f"{{{cell},{ms}}}" for cell, ms in zip(layout, times, strict=True)]
    rows = ["  " + ", ".join(steps[i : i + 14]) for i in range(0, len(steps), 14)]
    kinds = {kind: ", ".join(c_name(a) for a in animations if a.kind == kind) for kind in ("calm", "silly", "asleep")}
    return FRAMES_H.format(
        names=", ".join(map(c_name, animations)),
        cells=max(layout) + 1,
        anims=",\n".join(anims),
        steps=",\n".join(rows),
        **kinds,
    )


def frames_json(animations, layout):
    anims, cells = {}, iter(layout)
    for a in animations:
        steps = [[next(cells), ms] for _, ms in a.frames]
        anims[a.name] = {"ms": sum(ms for _, ms in a.frames), "steps": steps}
    return json.dumps({"cols": COLS, "cells": max(layout) + 1, "anims": anims})


def draw(name, layout, folder):
    animations = film(name)
    write(f"{folder}/assets/{name}.svg.xz", sheet(cells_of(animations, layout)))
    write(f"{folder}/assets/faces/{name}.svg", face())
    return timing(animations)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else ROOT
    names = list(animals)
    first = film(names[0])  # it decides where everything goes
    layout = lay_out(first)
    with ProcessPoolExecutor() as pool:
        for name, its_timing in zip(names, pool.map(draw, names, repeat(layout), repeat(folder)), strict=True):
            if its_timing != timing(first):
                sys.exit(f"the {name} does not keep to the others' timing")
    write(f"{folder}/native/frames.h", frames_h(first, layout))
    write(f"{folder}/tools/frames.json", frames_json(first, layout))
    print(f"{len(names)} animals, {len(first)} animations, {max(layout) + 1} drawings of each")


if __name__ == "__main__":
    main()
