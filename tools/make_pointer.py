#!/usr/bin/env python3
"""Builds the laser-dot pointer theme in cursors/CuteCursor (needs rsvg-convert, magick).

Only the arrow and the hand become a dot. Every other shape (text, resize, grab...)
is inherited from Adwaita, so those keep telling you what they tell you.
"""

import os
import shutil
import struct
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/cursors/CuteCursor"
SIZES = (24, 32, 48, 72)

THEME = """\
[Icon Theme]
Name=CuteCursor
Comment=The laser dot that CuteCursor's pets chase
Inherits=Adwaita
"""
GLOW = """
<radialGradient id="g">
  <stop offset="0" stop-color="#ff2a3c" stop-opacity=".85"/>
  <stop offset=".45" stop-color="#ff2a3c" stop-opacity=".3"/>
  <stop offset="1" stop-color="#ff2a3c" stop-opacity="0"/>
</radialGradient>"""
DOT = """
<circle cx="12" cy="12" r="10.5" fill="url(#g)"/>
<circle cx="12" cy="12" r="4.4" fill="#fff" fill-opacity=".9"/>
<circle cx="12" cy="12" r="3.6" fill="#f3142b"/>
<circle cx="11.2" cy="11.1" r="1.3" fill="#ffd5d8"/>"""
RING = """
<circle cx="12" cy="12" r="8" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="2.6"/>
<circle cx="12" cy="12" r="8" fill="none" stroke="#f3142b" stroke-width="1.5"/>"""

# Copies rather than links, which a plugin may not contain.
SHAPES = {("default", "left_ptr", "arrow"): DOT, ("pointer", "hand1", "hand2"): RING + DOT}


def pipe(data, *command):
    return subprocess.run(command, input=data, stdout=subprocess.PIPE, check=True).stdout


def image(shape, size):
    """One picture of an Xcursor file: its header, and premultiplied ARGB, little endian."""
    opening = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="{size}" height="{size}">'
    svg = f"{opening}<defs>{GLOW}</defs>{shape}</svg>"
    raw = pipe(pipe(svg.encode(), "rsvg-convert"), "magick", "png:-", "-depth", "8", "rgba:-")
    pixels = bytearray()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i : i + 4]
        pixels += bytes((b * a // 255, g * a // 255, r * a // 255, a))
    middle = size // 2
    return struct.pack("<9I", 36, 0xFFFD0002, size, 1, size, size, middle, middle, 0) + pixels


def cursor(shape):
    """An Xcursor file: a header, a table of contents, and a picture for each size."""
    images = [image(shape, size) for size in SIZES]
    contents, at = b"", 16 + 12 * len(images)
    for size, picture in zip(SIZES, images, strict=True):
        contents += struct.pack("<3I", 0xFFFD0002, size, at)
        at += len(picture)
    return b"Xcur" + struct.pack("<3I", 16, 0x10000, len(images)) + contents + b"".join(images)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(f"{OUT}/cursors")
    with open(f"{OUT}/index.theme", "w") as theme:
        theme.write(THEME)
    for names, shape in SHAPES.items():
        data = cursor(shape)
        for name in names:
            with open(f"{OUT}/cursors/{name}", "wb") as file:
                file.write(data)


main()
