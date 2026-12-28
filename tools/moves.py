"""What every animal does all day: sit, blink, walk, run, pounce, sleep. See draw.py.

A move is (milliseconds a frame, whether it goes round and round, how many frames,
what frame i looks like).
"""

from body import *


def wave(i, n):
    """From 0 to 1 to -1 and back, over n frames."""
    return math.sin(TAU * i / n)


def tired(i):
    mouth = "pant" if i % 4 < 2 else "pant2"
    trudge = side(i / 8, 7, 4, -abs(wave(i, 8)), tired=True, ears=0.8, rot=6 + 3 * wave(i, 8), eyes="half", mouth=mouth)
    return trudge + drop(46 - i * 1.2, 36 + i * 2.4, 0.9)


def pant(i):
    sweat = drop(78, 20 + 4 * i) + (drop(23, 26 + 3 * i, 0.8) if i % 2 else "")
    face = dict(eyes=("half", "half", "closed", "half")[i], mouth=("pant", "pant2", "pant2", "pant")[i], ears=0.7)
    return sit(0, breath=(0, 1.4, 2.2, 1.4)[i], heady=(4, 3, 2, 3)[i], over=sweat, **face)


def meow(i):
    face = dict(eyes=("open", "happy", "happy")[i], mouth=("meow", "yawn", "meow")[i])
    return sit(i / 10, heady=(-1, -3, -1)[i], headrot=(0, -4, 0)[i], **face)


def run(i):
    tilt = wave(i, 6)
    return side(i / 6, 15, 10, -3 * tilt, True, pitch=-7 * tilt, ears=0.55, rot=-3 * tilt)


def bat(i):
    paw = ((76, 70, 74, 62), (82, 60, 84, 44), (84, 54, 86, 34), (82, 62, 86, 52))[i]
    return sit(i / 4, headx=2, headrot=4, turn=3, look=(1, -1), eyes="wide", mouth="smile", arm=paw)


MOVES = {
    "idle": (160, True, 8, lambda i: sit(i / 8, 0.6 * wave(i, 8))),
    "blink": (90, False, 3, lambda i: sit(0, eyes=("half", "closed", "half")[i])),
    "meow": (110, False, 3, meow),
    "walk": (75, True, 8, lambda i: side(i / 8, 8, 6, -1.4 * abs(wave(i, 8)))),
    "run": (55, True, 6, run),
    "tired": (95, True, 8, tired),
    "pant": (140, True, 4, pant),
    "crouch": (70, True, 4, lambda i: crouch(1, (0, 0.7, 0, -0.7)[i], eyes="wide", mouth="smile", ears=0.2)),
    "jump": (90, False, 3, lambda i: air(i)),
    "land": (80, False, 2, lambda i: (crouch(1, 0.4, eyes="squint", ears=0.6), crouch(0.4, 0.6, eyes="happy"))[i]),
    "bat": (95, True, 4, bat),
    "doze": (
        300,
        False,
        3,
        lambda i: loaf((0, 0.6, 0)[i], ("half", "half", "closed")[i], mouth=("flat", "flat", "smile")[i]),
    ),
    "sleep": (420, True, 6, lambda i: loaf((0, 0.8, 1.4, 1.6, 1, 0.4)[i], z=i / 6, mouth="smile")),
}
