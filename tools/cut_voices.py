#!/usr/bin/env python3
"""Cuts the voices in sounds/ out of recordings of real animals (needs ffmpeg).

    tools/cut_voices.py <folder with the recordings> [animal...]

sounds/CREDITS.md says where each recording comes from; those from freesound.org go
by their number there. Each is cut close, so it is heard the moment you click, rid
of the hum below the animal's voice, and made as loud as the others. An animal has
sounds 1, 2, 3... for a click, one of them at random, and "tired" for a click while
it is out of breath.
"""

import array
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATE = 32000
TICK = RATE // 100

# animal/sound: recording, from and to in seconds, lowest frequency to keep,
# and how fast to play it (slower is also lower) if not as recorded
CUTS = {
    "cat/1": ("niaou.flac", 0.10, 1.00, 250),
    "cat/2": ("cat_mewfood.wav", 0.55, 1.05, 700),
    "cat/3": ("cat_softmew.wav", 1.36, 1.80, 800),
    "cat/4": ("pleading.oga", 0.25, 1.30, 300),
    "cat/5": ("pleading.oga", 6.65, 7.70, 300),
    "cat/6": ("impatient.ogg", 4.70, 5.60, 300),
    "cat/tired": ("siamese.wav", 0.15, 1.10, 150),
    "dog/1": ("277058.mp3", 0, 0.39, 150),
    "dog/2": ("100032.mp3", 0, 0.32, 150),
    "dog/3": ("630648.mp3", 0.70, 1.05, 150),
    "dog/tired": ("630648.mp3", 0.70, 1.05, 100, 0.8),
    "panda/1": ("panda.ogg", 0.68, 1.30, 200),
    "panda/2": ("panda.ogg", 1.25, 1.86, 200),
    "panda/3": ("panda.ogg", 2.04, 2.50, 200),
    "panda/tired": ("panda.ogg", 2.04, 2.50, 150, 0.8),
    "frog/1": ("361117.mp3", 0.04, 0.42, 200),
    "frog/2": ("361117.mp3", 0.43, 0.82, 200),
    "frog/3": ("361117.mp3", 1.00, 1.36, 200),
    "frog/4": ("251938.mp3", 0, 0.52, 150),
    "frog/tired": ("251938.mp3", 0, 0.52, 120, 0.8),
    "rabbit/1": ("rabbit.wav", 11.80, 12.08, 250),
    "rabbit/2": ("rabbit.wav", 20.96, 21.12, 250),
    "rabbit/3": ("rabbit.wav", 22.52, 22.70, 250),
    "rabbit/4": ("rabbit.wav", 34.36, 34.76, 250),
    "rabbit/tired": ("rabbit.wav", 34.36, 34.76, 200, 0.8),
    "fox/1": ("173208.mp3", 0.46, 0.88, 300),
    "fox/2": ("173208.mp3", 0.90, 1.14, 300),
    "fox/3": ("173208.mp3", 1.16, 1.44, 300),
    "fox/tired": ("445659.mp3", 0.68, 1.26, 200),
    "penguin/1": ("penguin_01.flac", 0.05, 0.46, 200),
    "penguin/2": ("penguin_02.flac", 0.02, 0.47, 200),
    "penguin/tired": ("penguin_02.flac", 0.02, 0.47, 150, 0.8),
    "duck/1": ("418509.mp3", 0, 0.40, 200),
    "duck/2": ("719115.mp3", 0.12, 0.50, 250),
    "duck/3": ("719115.mp3", 0.58, 1.00, 250),
    "duck/tired": ("418509.mp3", 0, 0.40, 150, 0.8),
    "pig/1": ("233184.mp3", 0, 0.42, 120),
    "pig/2": ("233184.mp3", 0.64, 0.94, 120),
    "pig/3": ("233183.mp3", 0.66, 0.98, 120),
    "pig/4": ("233183.mp3", 1.34, 1.56, 120),
    "pig/tired": ("233187.mp3", 0.10, 0.78, 120),
    # A pig, slowed down: koalas grunt much the same, only lower.
    "koala/1": ("233184.mp3", 0, 0.42, 80, 0.6),
    "koala/2": ("233183.mp3", 0.66, 0.98, 80, 0.6),
    "koala/3": ("233187.mp3", 0.10, 0.52, 80, 0.65),
    "koala/tired": ("233186.mp3", 2.58, 2.92, 80, 0.6),
    "monkey/1": ("879962.mp3", 0.60, 0.98, 200),
    "monkey/2": ("879962.mp3", 1.62, 2.40, 200),
    "monkey/3": ("67361.mp3", 0.74, 1.50, 300),
    "monkey/tired": ("879962.mp3", 0.24, 0.44, 150, 0.8),
    "raccoon/1": ("637445.mp3", 1.08, 1.48, 400),
    "raccoon/2": ("637445.mp3", 2.12, 2.60, 400),
    "raccoon/3": ("637445.mp3", 7.38, 7.80, 400),
    "raccoon/tired": ("637445.mp3", 2.12, 2.60, 300, 0.75),
    # A guinea pig, which squeaks like a hamster, only louder.
    "hamster/1": ("wheek.ogg", 0.92, 1.24, 500),
    "hamster/2": ("wheek.ogg", 1.72, 2.12, 500),
    "hamster/3": ("wheek.ogg", 6.34, 6.72, 500),
    "hamster/4": ("wheek.ogg", 6.76, 7.12, 500),
    "hamster/tired": ("happy.ogg", 3.10, 3.40, 200),
}


def ffmpeg(*arguments, sound=None):
    return subprocess.run(["ffmpeg", "-v", "error", *arguments], input=sound, capture_output=True, check=True).stdout


def cut(source, start, end, low, speed=1):
    """A stretch of a recording, as numbers from -1 to 1."""
    slowed = f"aresample=48000,asetrate={int(48000 * speed)}," if speed != 1 else ""
    clean = f"atrim={start}:{end},asetpts=PTS-STARTPTS,{slowed}highpass=f={low},highpass=f={low},aresample={RATE}"
    raw = ffmpeg("-i", source, "-ac", "1", "-af", clean, "-f", "s16le", "-")
    return [v / 32768 for v in array.array("h", raw)]


def mean(sound):
    return math.sqrt(sum(v * v for v in sound) / len(sound))


def levels(sound):
    """How loud it is in every hundredth of a second."""
    return [mean(sound[i : i + TICK]) for i in range(0, len(sound) - TICK, TICK)]


def trim(sound):
    """Without the silence around it."""
    loud = levels(sound)
    heard = [i for i, v in enumerate(loud) if v > max(loud) * 0.05]
    return sound[max(0, heard[0] - 1) * TICK : (heard[-1] + 3) * TICK]


def master(sound):
    """As loud as the others, judged by its loudest fifth of a second, without clipping or clicks."""
    gain = 0.16 / mean(sorted(levels(sound))[-20:])
    fade_in, fade_out = RATE * 4 // 1000, RATE * 60 // 1000
    return [
        math.tanh(v * gain * 1.15) / 1.15 * min(1, i / fade_in, (len(sound) - i) / fade_out)
        for i, v in enumerate(sound)
    ]


def save(sound, file):
    os.makedirs(os.path.dirname(file), exist_ok=True)
    raw = array.array("h", (int(v * 32000) for v in sound)).tobytes()
    plain = ("-fflags", "+bitexact", "-map_metadata", "-1")  # nothing in it but the sound
    ffmpeg("-y", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", *plain, file, sound=raw)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    recordings, *wanted = sys.argv[1:]
    for name, (file, *how) in CUTS.items():
        if wanted and name.split("/")[0] not in wanted:
            continue
        sound = master(trim(cut(os.path.join(recordings, file), *how)))
        save(sound, f"{ROOT}/sounds/{name}.wav")
        print(f"{name}: {file:16} {len(sound) / RATE:.2f} s, peak {max(map(abs, sound)):.2f}")


main()
