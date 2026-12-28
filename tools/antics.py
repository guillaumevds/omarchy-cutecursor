"""Everything the animals do when they are bored.

    antic("name", frames)       something silly
    habit("name", frames)       one of the small things that come between those
    dream("name", frames)       for when it is asleep

A frame is (drawing, milliseconds), or (name of a move, how many times). Take your
time: a pause costs nothing and is half the joke. The same drawing used twice is
stored once.

An antic can also take the animal for a ride: path="FLOAT", say, during=(1, 9) for
as long as frames 1 up to 9 play, or during="run" for as long as it runs. `ride` in
native/brain.c has the paths.

draw.py reads this file once for every animal: `A` is the one being drawn.
"""

from body import *
from body import A

RED, GOLD, SKY, GREEN, VIOLET = "#ff4d5e", "#ffd23f", "#8fd3ff", "#6fcf7c", "#b48cf2"
INK, STEEL, CREAM, WOOD, PAPER = "#2b2b38", "#c3cad6", "#fff3e0", "#b9793f", "#f4efe4"

antics = []


def antic(name, frames, path=None, during=None, kind="silly"):
    antics.append(dict(name=name, kind=kind, frames=frames, path=path, during=during))


def habit(name, frames):
    antic(name, frames, kind="calm")


def dream(name, frames):
    antic(name, frames, kind="asleep")


def at(ms, *frames):
    return [(fr, ms) for fr in frames]


# ------------------------------------------------------------------ props, drawn around 0,0


def put(art, x, y, s=1.0, rot=0, flip=False):
    t = f"translate({f(float(x))} {f(float(y))})"
    if rot:
        t += f" rotate({f(float(rot))})"
    if s != 1 or flip:
        t += f" scale({-s if flip else s:.3g} {s:.3g})"
    return f'<g transform="{t}">{art}</g>'


def box_(x, y, w, h, r, fill, o=2.4):
    s = f' stroke="{L}" stroke-width="{f(o)}"' if o else ""
    return f'<rect x="{f(float(x))}" y="{f(float(y))}" width="{f(float(w))}" height="{f(float(h))}" rx="{f(float(r))}" fill="{fill}"{s}/>'


def lines(d, color, w=1.8, halo=2.2):
    """A thin colored line that shows on any background."""
    return path(d, o=w + halo) + path(d, o=w, stroke=color)


def star(r=5, fill=GOLD, o=1.4):
    pts = [
        (
            math.sin(TAU * i / 10) * (r if i % 2 == 0 else r * 0.45),
            -math.cos(TAU * i / 10) * (r if i % 2 == 0 else r * 0.45),
        )
        for i in range(10)
    ]
    return path("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z", fill, o)


HEART = path("M0 5C-8 -0.5 -5 -7 0 -3C5 -7 8 -0.5 0 5Z", RED, 1.5)


def note(c=GOLD):
    return lines("M1.6 3V-7q1 3 5 3.6", c, 2, 2.4) + ell(-1, 3.4, 3.2, 2.5, c, 1.3, -20)


def ball(r=8.0, c=RED):
    return ell(0, 0, r, r, c, 2.4) + path(
        f"M{-r * 0.8} {-r * 0.3}Q0 {-r * 0.9} {r * 0.8} {r * 0.1}M{-r * 0.85} {r * 0.3}Q0 {-r * 0.4} {r * 0.5} {r * 0.75}M{-r * 0.2} {-r * 0.9}Q{r * 0.7} 0 {-r * 0.1} {r * 0.9}",
        o=1.1,
        stroke="#ffffff",
        extra=' stroke-opacity="0.7"',
    )


def fish(c="#ff9a3c", bones=False):
    if bones:
        return (
            lines("M-9 0H7M-5 -3.6V3.6M-1 -4.4V4.4M3 -3.6V3.6M-9 0l-4 -4M-9 0l-4 4", WHITE, 1.9, 2.4)
            + ell(9, 0, 4.2, 4, WHITE, 1.5)
            + ell(10, -1, 1, 1, INK, 0)
        )
    return (
        path("M-8 0l-6.5 -5q2 5 0 10Z", c, 1.8)
        + path("M-9 0Q0 -9 10 0Q0 9 -9 0Z", c, 1.8)
        + ell(5.6, -1.2, 1.3, 1.3, INK, 0)
        + path("M1 -3.6q2.4 3.6 0 7.2", o=1.1)
    )


def food(left=False):
    """Its favorite, or what is left of it."""
    return A.food(left) if A.food else fish(bones=left)


def mouse(up=False):
    o = path("M-7 -2q-6 1 -8 -4", o=3.4) + path("M-7 -2q-6 1 -8 -4", o=1.6, stroke="#f2a6b4")
    o += path("M-8 0Q-8 -9 1 -8Q8 -6.5 10 -1.4Q10 0 8 0Z", "#b9b7c9", 1.8)
    return (
        o
        + ell(2, -8, 3, 3, "#f2a6b4", 1.6)
        + ell(6, -4, 1, 1.1, INK, 0)
        + ell(10, -1.8, 1.2, 1.1, "#f2a6b4", 0)
        + (ell(8.6, -0.8, 1.5, 1.2, "#7a2a3c", 0) if up else "")
    )


def butterfly(open_=True):
    w = 1 if open_ else 0.38
    o = "".join(
        ell(s * 5.4 * w, -3, 5.4 * w, 5, VIOLET, 1.5) + ell(s * 4 * w, 3.4, 3.8 * w, 3.4, "#ff9ad5", 1.4)
        for s in (-1, 1)
    )
    return o + path("M0 -5V6", o=2.6) + path("M0 -5l-2 -4M0 -5l2 -4", o=1.1)


def cup(steam=0):
    m = (
        path("M5 -9q7 0 5 5q-2 4 -6 3", o=5.4)
        + path("M5 -9q7 0 5 5q-2 4 -6 3", o=2.2, stroke="#e8f1ff")
        + path("M-6 -12h12v10q0 2 -2 2h-8q-2 0 -2 -2Z", "#e8f1ff", 2.4)
    )
    if steam:
        m += lines(f"M-2.5 -15q{2 * steam} -3 0 -6M2.5 -15q{2 * steam} -3 0 -6", WHITE, 1.4, 1.4)
    return m


def shades(rot=0):
    return g(
        path("M-16 -3.4H16", o=3)
        + path(
            "M-15.6 -3.6h13.4q0 9 -6.7 9q-6.7 0 -6.7 -9ZM2.2 -3.6h13.4q0 9 -6.7 9q-6.7 0 -6.7 -9Z", INK, 1.8, "#101018"
        )
        + path("M-12.6 -1.6l4 0M5.2 -1.6l4 0", o=1.5, stroke="#9fb4d8"),
        rot,
    )


def puff(x, y, s=1.0):
    return put(
        ell(-4, 1, 4, 3.6, WHITE, 1.4)
        + ell(4, 1, 4, 3.6, WHITE, 1.4)
        + ell(0, -2, 5, 4.4, WHITE, 1.4)
        + ell(0, 1.6, 6, 3, WHITE, 0),
        x,
        y,
        s,
    )


def stars(k, y=12, r=22):
    """Seeing stars: three of them circling the head."""
    return "".join(
        put(star(4.2), 50 + r * math.cos(TAU * (k + i / 3)), y + 5 * math.sin(TAU * (k + i / 3))) for i in range(3)
    )


def bubble(x, y, what):
    """A thought, for when it is asleep."""
    return (
        ell(x - 18, y + 21, 1.8, 1.8, WHITE, 1.2)
        + ell(x - 13.5, y + 15, 2.8, 2.6, WHITE, 1.3)
        + ell(x, y, 17, 12, WHITE, 1.8)
        + what
    )


def hat(x, y, rot=0, s=1.0):  # a fedora
    return put(
        path("M-10 0Q-9 -13 -3 -11.6Q0 -10 3 -11.6Q9 -13 10 0Z", INK, 2, "#101018")
        + path("M-10 -1.6q10 3 20 0", o=3, stroke=RED)
        + ell(0, 0.6, 16, 3.2, INK, 2),
        x,
        y,
        s,
        rot,
    )


def squash(art, sx, sy):
    return g(art, cx=50, cy=91, sx=sx, sy=sy)


# ------------------------------------------------------------------ small habits


def _look(x, lx=None, **hd):
    return sit(0.1 * x, headx=x, turn=1.6 * x, look=(x * 0.35 if lx is None else lx, 0), **{"mouth": "flat", **hd})


habit(
    "look",
    at(260, _look(-2))
    + at(900, _look(-4))
    + at(200, _look(0))
    + at(200, _look(2))
    + at(800, _look(4))
    + at(260, _look(0)),
)
habit(
    "sigh",
    [
        (sit(0, heady=h, headrot=r, eyes=e, mouth=m, ears=a), ms)
        for h, r, e, m, a, ms in (
            (1, 0, "half", "flat", 0.2, 230),
            (-2, 0, "half", "puff", 0.2, 500),
            (3, 5, "half", "meow", 0.5, 260),
            (4, 8, "half", "flat", 0.7, 700),
            (4, 8, "closed", "flat", 0.7, 600),
            (4, 8, "half", "flat", 0.7, 900),
        )
    ],
)
habit(
    "yawn",
    [
        (sit(0, heady=h, headrot=r, eyes=e, mouth=m, ears=a), ms)
        for h, r, e, m, a, ms in (
            (0, 0, "half", "flat", 0, 250),
            (-1, -3, "closed", "meow", 0.2, 170),
            (-3, -7, "closed", "yawn", 0.6, 200),
            (-4, -9, "closed", "yawn", 0.8, 650),
            (-3, -7, "closed", "yawn", 0.6, 170),
            (0, 0, "closed", "smile", 0.1, 200),
            (0, 0, "half", "smile", 0, 500),
        )
    ],
)
_wash = [
    sit(
        i / 6,
        headx=2,
        heady=3 + (0, -1, -2, -1)[i],
        headrot=10,
        turn=3,
        eyes="closed",
        mouth="lick" if i in (0, 1) else "smile",
        arm=(74, 66, 64, 55 + (0, -2, -4, -2)[i]),
    )
    for i in range(4)
]
habit("lick", at(130, *_wash) * 4 + at(600, sit(0, eyes="half", mouth="blep")))
_itch = [
    sit(0, headx=-3, heady=3, headrot=-14 + 2 * j, eyes="squint", ears=0.3, arm=(86, 58 + j, 73 + 2 * j, 33 + 4 * j))
    for j in (-1, 1)
]
habit("scratch", at(60, *_itch) * 9 + at(500, sit(0, eyes="closed")) + at(60, *_itch) * 5)
habit(
    "stretch",
    [
        (stretch(k, eyes=e, mouth=m), ms)
        for k, e, m, ms in (
            (0.3, "half", "smile", 170),
            (0.8, "closed", "smile", 170),
            (1, "closed", "yawn", 700),
            (1, "happy", "yawn", 300),
            (0.8, "happy", "smile", 170),
            (0.3, "open", "smile", 200),
        )
    ],
)
_blep = sit(0, mouth="blep")
habit(
    "blep",
    at(1100, _blep)
    + at(100, sit(0, eyes="half", mouth="blep"), sit(0, eyes="closed", mouth="blep"))
    + at(700, _blep)
    + at(1300, sit(0.2, headx=2, headrot=12, mouth="blep"))
    + at(700, sit(0.2, headx=2, headrot=12, mouth="blep", eyes="cross"))
    + at(400, sit(0, eyes="wide", mouth="flat")),
)
habit(
    "peekaboo",
    at(700, sit(0, eyes="closed", arm=(74, 60, 60, 36), armL=(26, 60, 40, 36)))
    + at(300, sit(0, eyes=("closed", "open"), arm=(76, 62, 66, 42), armL=(26, 60, 40, 36)))
    + at(600, sit(0, eyes="closed", arm=(74, 60, 60, 36), armL=(26, 60, 40, 36)))
    + at(900, sit(0.2, heady=-3, eyes="wide", mouth="grin", arm=(84, 60, 82, 42), armL=(16, 60, 18, 42))),
)

# ------------------------------------------------------------------ visitors

_way = [(90, 34), (86, 14), (68, 6), (44, 5), (18, 10), (9, 30), (20, 8), (56, 5)]


def _fly(x, y, up):
    return (
        ell(x, y, 4, 3.4, WHITE, 0)
        + ell(x, y, 2.6, 2.2, INK, 1.2)
        + (
            ell(x - 2.4, y - 3, 2.6, 1.6, WHITE, 0.9, 30) + ell(x + 2.4, y - 3, 2.6, 1.6, WHITE, 0.9, -30)
            if up
            else ell(x - 3, y - 0.6, 2.8, 1.3, WHITE, 0.9) + ell(x + 3, y - 0.6, 2.8, 1.3, WHITE, 0.9)
        )
    )


def _watch(x, y, art, **hd):
    d = math.hypot(x - 50, y - 36) or 1
    return sit(
        0.1,
        headx=(x - 50) * 0.07,
        heady=-1,
        turn=(x - 50) * 0.08,
        look=((x - 50) / d * 1.7, (y - 36) / d * 2),
        over=art,
        **hd,
    )


antic(
    "fly",
    at(
        210,
        *[
            _watch(x, y, _fly(x, y, i % 2), eyes="open" if i < 5 else "wide", mouth="flat")
            for i, (x, y) in enumerate(_way)
        ],
    )
    + at(160, sit(0.3, headx=5, heady=-5, headrot=8, eyes="squint", mouth="yawn", over=_fly(62, 30, 1)))
    + at(260, *[sit(0, eyes=e, mouth="puff") for e in ("wide", "half", "wide")])
    + at(600, sit(0, eyes="cross", mouth="puff"))
    + at(300, sit(0, eyes="wide", mouth="meow", over=_fly(62, 44, 1)), _watch(80, 24, _fly(80, 24, 0), mouth="flat"))
    + at(1100, sit(0, eyes="half", mouth="flat", ears=0.4)),
)

_nose = [sit(0, eyes="cross", mouth="flat", over=put(butterfly(o), 50, 37 if o else 38)) for o in (1, 0)]
antic(
    "butterfly",
    at(
        180,
        *[
            _watch(x, y, put(butterfly(i % 2), x, y), mouth="smile")
            for i, (x, y) in enumerate(((90, 20), (80, 10), (66, 14), (57, 24)))
        ],
    )
    + at(320, *_nose) * 3
    + at(200, sit(0, heady=-2, headrot=-4, eyes="closed", mouth="meow", over=put(butterfly(1), 49, 35)))
    + at(350, sit(0, heady=-4, headrot=-8, eyes="closed", mouth="yawn", over=put(butterfly(0), 48, 31)))
    + at(
        420,
        sit(
            0,
            heady=6,
            headrot=4,
            eyes="squint",
            mouth="teeth",
            ears=0.8,
            over=put(butterfly(1), 78, 14, rot=30) + drop(38, 62, 0.7) + drop(62, 64, 0.7) + drop(50, 66, 0.7),
        ),
    )
    + at(500, _watch(90, 16, put(butterfly(0), 90, 12), mouth="flat"))
    + at(500, sit(0, eyes="half", mouth="blep")),
)

antic(
    "rodent",
    at(
        260,
        sit(0, look=(-1.4, 0), headx=-2, mouth="flat", over=put(mouse(), 88, 91, flip=True)),
        sit(0, look=(-1.4, 0), headx=-2, mouth="flat", over=put(mouse(), 76, 80, rot=60, flip=True)),
    )
    + at(200, sit(0, look=(1.4, 0), headx=1, mouth="flat", over=put(mouse(), 72, 42, rot=60, flip=True)))
    + at(900, sit(0, eyes="open", mouth="flat", over=put(mouse(), 50, 20)))
    + at(500, sit(0, eyes="roll", mouth="flat", over=put(mouse(), 50, 20)))
    + at(
        350,
        *[
            sit(0, eyes="roll", mouth="flat", over=put(mouse(u), 50, 20) + (put(note(), 70, 10, 0.8) if u else ""))
            for u in (1, 0, 1)
        ],
    )
    + at(900, sit(0, eyes="half", mouth="flat", over=put(mouse(), 50, 20)))
    + at(200, sit(0, eyes="wide", mouth="meow", arm=(78, 40, 60, 16), over=put(mouse(1), 26, 14, rot=-20, flip=True)))
    + at(260, sit(0, look=(-1.4, 1), headx=-2, eyes="wide", mouth="meow", over=put(mouse(), 12, 90, flip=True)))
    + at(700, sit(0, eyes="glare", mouth="frown", ears=0.5)),
)

# ------------------------------------------------------------------ toys and hobbies

_wool = lambda x, y, r=8.0, rot=0, c=RED: put(ball(r, c), x, y, rot=rot)
_thread = lambda d: lines(d, RED, 1.8, 1.6)
_tangle = _thread("M31 72Q50 60 70 74M30 80Q50 90 70 68M36 62Q56 74 66 86M34 30Q52 40 70 26M32 40Q50 24 71 40")
antic(
    "yarn",
    at(300, sit(0, look=(1.4, 1.6), headx=2, over=_wool(82, 83)))
    + at(150, sit(0.2, look=(1.4, 1.6), headx=3, eyes="wide", arm=(78, 62, 80, 70), over=_wool(84, 83, rot=40)))
    + at(
        150,
        sit(
            0.4,
            look=(1.4, 1.6),
            headx=3,
            eyes="wide",
            arm=(78, 66, 84, 74),
            over=_wool(80, 82, rot=90) + _thread("M72 90q-10 3 -22 0"),
        ),
    )
    + at(
        150,
        sit(
            0.2,
            look=(-1, 1.6),
            eyes="wide",
            arm=(70, 66, 60, 78),
            armL=(26, 62, 30, 76),
            over=_wool(46, 82, rot=160) + _thread("M54 88q14 4 34 0"),
        ),
    )
    + at(
        150,
        sit(
            0.4,
            look=(1, 1.6),
            eyes="happy",
            mouth="grin",
            arm=(72, 66, 66, 78),
            armL=(30, 62, 40, 76),
            over=_wool(54, 82, rot=230) + _thread("M16 90q14 4 32 -2M60 84q12 8 28 4"),
        ),
    )
    + at(
        130,
        *[
            sit(
                0.2 * i,
                headrot=r,
                eyes="squint",
                mouth="teeth",
                arm=(80, 60, 74 + r / 4, 60),
                armL=(20, 60, 26 + r / 4, 60),
                over=_tangle,
            )
            for i, r in enumerate((-10, 10))
        ],
    )
    * 4
    + at(1300, sit(0, eyes="half", mouth="flat", ears=0.4, over=_tangle + _wool(80, 83)))
    + at(500, sit(0, eyes="closed", mouth="frown", ears=0.6, over=_tangle + _wool(80, 83))),
)


def _balls(k):
    o = ""
    for i, c in enumerate((RED, GOLD, SKY)):
        t = (k + i / 3) % 1
        o += put(
            ball(5.4, c), 26 + 48 * t, 50 - 42 * 4 * t * (1 - t) * 0.98 if t < 0.8 else 50 - 26 * (1 - t) * 5 * 0.98
        )
    return o


_jug = [
    sit(
        0.1,
        look=((-1, 0, 1)[i % 3], -2.4),
        eyes="open",
        mouth="blep",
        arm=(82, 66, 76, (56, 50)[i % 2]),
        armL=(18, 66, 24, (50, 56)[i % 2]),
        over=_balls(i / 6),
    )
    for i in range(6)
]
antic(
    "juggle",
    at(95, *_jug) * 5
    + at(
        200,
        sit(
            0,
            heady=3,
            eyes="squint",
            mouth="teeth",
            ears=0.7,
            over=_wool(58, 14, 5.4) + _wool(24, 86, 5.4, c=GOLD) + _wool(80, 86, 5.4, c=SKY),
        ),
    )
    + at(
        170,
        *[
            sit(
                0,
                heady=2,
                headrot=4,
                eyes="dizzy",
                mouth="blep",
                over=stars(i / 6) + _wool(24, 86, 5.4, c=GOLD) + _wool(80, 86, 5.4, c=SKY),
            )
            for i in range(2)
        ],
    )
    * 5,
)

_bongo = lambda l, r, **hd: sit(
    0.1,
    headrot=(-4 if l else 4 if r else 0),
    arm=(76, 62, 65, 72 if r else 58),
    armL=(24, 62, 35, 72 if l else 58),
    held="".join(
        put(path("M-12 0L-9 15H9L12 0Z", WOOD, 2.4) + ell(0, 0, 12, 4.4, CREAM, 2.4), x, 76) for x in (36, 64)
    ),
    **hd,
)
_beat = [_bongo(1, 0, mouth="smile"), _bongo(0, 1, mouth="smile")]
antic(
    "bongo",
    (at(150, *_beat) * 3 + at(90, *_beat) * 4 + at(300, _bongo(0, 0))) * 2
    + at(80, *_beat) * 6
    + at(700, _bongo(1, 1, eyes="happy", mouth="grin")),
)


def _guitar(k, **hd):
    neck = put(
        box_(8, -2.6, 28, 5.2, 1.6, "#7a4a28", 2)
        + box_(34, -4, 8, 8, 2, INK, 2)
        + path("M-14 0Q-14 -11 -4 -9Q2 -7 8 -8Q13 0 8 8Q2 7 -4 9Q-14 11 -14 0Z", RED, 2.4)
        + ell(-1, 0, 3.6, 3.6, INK, 0)
        + path("M-9 -1H36M-9 1H36", o=0.7, stroke=WHITE),
        44,
        76,
        rot=-24,
    )
    return sit(
        k / 4,
        held=neck,
        armL=(26, 70, 38, (70, 76, 82, 76)[k]),
        arm=(80, 72, (72, 74, 72, 70)[k], 62),
        headrot=(-5, 0, 5, 0)[k],
        over="".join(put(note(c), x + 2 * math.sin(k), y - 3 * k, 0.9) for x, y, c in ((14, 34, GOLD), (86, 30, SKY)))
        if hd.get("mouth") != "yawn"
        else put(note(), 12, 18) + put(note(SKY), 88, 18) + put(star(), 22, 52),
        **hd,
    )


antic(
    "guitar",
    at(140, *[_guitar(k, eyes="closed") for k in range(4)]) * 4
    + at(110, *[_guitar(k, eyes="squint", mouth="yawn", ears=0.3) for k in (0, 2)]) * 6
    + at(800, _guitar(1, eyes=("closed", "open"), mouth="blep")),
)

_disco = lambda side, up: sit(
    0.25 * side,
    headx=5 * side,
    headrot=9 * side,
    eyes="happy",
    mouth="grin" if up else "smile",
    arm=(84, 62, 84 if side > 0 else 70, 34 if side > 0 else 72),
    armL=(16, 62, 16 if side < 0 else 30, 34 if side < 0 else 72),
    over=put(note((GOLD, SKY)[side > 0]), 50 - 34 * side, 22 - 5 * up)
    + put(note((VIOLET, GREEN)[side > 0]), 50 - 40 * side, 48 - 5 * up, 0.8),
)
antic(
    "dance",
    at(150, _disco(1, 0), _disco(1, 1), _disco(-1, 0), _disco(-1, 1)) * 5
    + at(700, sit(0, eyes=("open", "closed"), mouth="blep", arm=(86, 56, 84, 34))),
)

_hoop = lambda k: (50 + 5 * math.cos(TAU * k), 74 + 2 * math.sin(TAU * k), 9 * math.sin(TAU * k + 1))


def _hula(k, **hd):
    x, y, r = _hoop(k)
    half = lambda sweep, col, w: g(path(f"M{x - 34} {y}A34 8 0 0 {sweep} {x + 34} {y}", o=w, stroke=col), r, x, y)
    return sit(
        k,
        headx=-4 * math.cos(TAU * k),
        back=half(1, L, 6) + half(1, "#ff7ac0", 3),
        arm=(84, 58, 80, 42),
        armL=(16, 58, 20, 42),
        over=half(0, L, 6) + half(0, "#ff7ac0", 3),
        **hd,
    )


antic(
    "hula",
    at(110, *[_hula(k / 6, eyes="happy", mouth="grin") for k in range(6)]) * 5
    + at(
        160,
        sit(
            0,
            eyes="wide",
            mouth="flat",
            look=(0, 2),
            over=g(
                path("M12 88A38 6 0 0 0 88 88A38 6 0 0 0 12 88Z", o=6)
                + path("M12 88A38 6 0 0 0 88 88A38 6 0 0 0 12 88Z", o=3, stroke="#ff7ac0")
            ),
        ),
    )
    + at(
        900,
        sit(
            0,
            eyes="half",
            mouth="flat",
            over=path("M12 88A38 6 0 0 0 88 88A38 6 0 0 0 12 88Z", o=6)
            + path("M12 88A38 6 0 0 0 88 88A38 6 0 0 0 12 88Z", o=3, stroke="#ff7ac0"),
        ),
    ),
)


def _easel(k):
    """Its masterpiece, k strokes in: a self-portrait, as a fish."""
    o = (
        path("M76 60L70 91M90 60L96 91", o=5)
        + path("M76 60L70 91M90 60L96 91", o=2.2, stroke=WOOD)
        + box_(68, 34, 29, 27, 1.5, WHITE, 2.4)
    )
    if k > 0:
        o += path("M72 47Q82 38 91 47", o=2.6, stroke=RED)
    if k > 1:
        o += path("M91 47Q82 57 72 47", o=2.6, stroke=RED)
    if k > 2:
        o += put(fish(), 82, 47, 0.95)
    return o


_beret = lambda x=50, y=20, r=0: put(ell(0, 0, 17, 6.4, RED, 2.2, -8) + path("M1 -6l1.6 -4", o=2.6), x, y, 1, r)
antic(
    "paint",
    [
        (
            sit(
                0,
                left=True,
                headx=-4,
                turn=t,
                look=(l, 0),
                eyes=e,
                mouth=m,
                arm=a,
                back=_easel(k),
                over=_beret(46, 19)
                + (
                    put(
                        path("M0 0L10 -8", o=4)
                        + path("M0 0L10 -8", o=1.8, stroke=WOOD)
                        + ell(10.6, -8.6, 2.2, 1.8, RED, 1.2, -40),
                        a[2],
                        a[3],
                    )
                    if a
                    else ""
                ),
            ),
            ms,
        )
        for k, t, l, e, m, a, ms in (
            (0, 3, 1.4, "open", "flat", None, 700),
            (0, 3, 1.4, "half", "blep", (74, 66, 66, 58), 300),
            (1, 3, 1.4, "open", "blep", (76, 62, 74, 50), 300),
            (1, 3, 1.4, "half", "blep", (76, 66, 70, 60), 300),
            (2, 3, 1.4, "open", "blep", (76, 66, 74, 60), 300),
            (2, 0, 0, "half", "flat", None, 700),
            (3, 3, 1.4, "open", "blep", (76, 62, 74, 52), 500),
            (3, 3, 1.4, "happy", "smile", None, 500),
            (3, 0, 0, "happy", "grin", None, 1300),
        )
    ],
)


def _paper(turn=0):
    o = path("M22 58L49 61V90L22 87Z", PAPER, 2.4) + path("M78 58L51 61V90L78 87Z", PAPER, 2.4)
    o += (
        path("M27 64l17 1.6", o=3, stroke=INK)
        + path("M27 70l17 1.4M27 74.5l17 1.4M27 79l17 1.4M56 81l17 -1.4M56 85l17 -1.4", o=1.2, stroke="#8b8798")
        + put(mouse(), 63, 76, 0.95)
    )
    if turn:
        o += path(
            f"M50 61Q{50 + 14 * turn} 48 {50 + 22 * turn} 58L{50 + 20 * turn} 86Q{50 + 12 * turn} 78 50 90Z", WHITE, 2.2
        )
    return o


_read = lambda lx, turn=0, **hd: sit(
    0,
    heady=2,
    look=(lx, 1.6),
    arm=(76, 72, 72, 76),
    armL=(24, 72, 28, 76),
    over=_paper(turn) + ell(79, 77, 5.2, 4.8, A.hand) + ell(21, 77, 5.2, 4.8, A.hand),
    **{"mouth": "flat", **hd},
)
antic(
    "read",
    at(450, _read(-1.4), _read(0), _read(1.4), _read(-1.4), _read(0), _read(1.4))
    + at(170, _read(0, 1), _read(0, -1))
    + at(450, _read(-1.4), _read(0))
    + at(900, _read(1.2, eyes="wide", mouth="meow"))
    + at(1000, _read(0, eyes="heart", mouth="lick")),
)


def _easy(k, **hd):  # curls: the bar goes from the floor to overhead
    y = (84, 66, 52, 20)[k]
    bar = lines(f"M14 {y}H86", STEEL, 3, 3) + "".join(
        box_(x - 4, y - 11, 8, 22, 3, INK, 2) + box_(x + (5 if x > 50 else -10), y - 7, 5, 14, 2, RED, 1.8)
        for x in (13, 87)
    )
    return sit(
        0,
        heady=(4, 3, 3, 7)[k],
        arm=(80, (76, 72, 66, 44)[k], 72, y),
        armL=(20, (76, 72, 66, 44)[k], 28, y),
        **({"back": bar} if k == 3 else {"held": bar}),
        **hd,
    )


antic(
    "weights",
    at(500, _easy(0, eyes="open"))
    + at(350, _easy(0, eyes="closed", mouth="puff"))
    + at(260, _easy(1, eyes="squint", mouth="teeth", ears=0.5), _easy(2, eyes="squint", mouth="teeth", ears=0.7))
    + at(300, _easy(1, eyes="squint", mouth="teeth", ears=0.6), _easy(2, eyes="squint", mouth="teeth", ears=0.7))
    + at(
        110,
        *[
            _easy(
                3,
                eyes="wide",
                mouth="teeth",
                ears=0.8,
                headrot=r,
                over=drop(84, 34 + 4 * r) + drop(14, 40 - 4 * r, 0.8),
            )
            for r in (-2, 2)
        ],
    )
    * 5
    + at(260, _easy(0, eyes="squint", mouth="teeth", ears=1))
    + at(1000, _easy(0, eyes="closed", mouth="pant2", ears=0.6)),
)

_box = lambda l, r, **hd: sit(
    0.2,
    headx=(-3 if l else 3 if r else 0),
    headrot=(-6 if l else 6 if r else 0),
    arm=(80, 60, 90 if r else 66, 44 if r else 56),
    armL=(20, 60, 10 if l else 34, 44 if l else 56),
    over="".join(
        ell(x, y, 8, 7.4, RED, 2.4) + ell(x - 2.4, y - 2.6, 2, 1.4, WHITE, 0)
        for x, y in ((90 if r else 66, 44 if r else 56), (10 if l else 34, 44 if l else 56))
    ),
    **hd,
)
antic(
    "boxing",
    at(
        110,
        _box(0, 0, eyes="glare"),
        _box(1, 0, eyes="glare", mouth="teeth"),
        _box(0, 0, eyes="glare"),
        _box(0, 1, eyes="glare", mouth="teeth"),
    )
    * 5
    + at(
        180,
        sit(
            0,
            heady=4,
            headrot=-10,
            eyes="squint",
            mouth="teeth",
            ears=0.7,
            arm=(82, 50, 68, 34),
            over=ell(68, 34, 8, 7.4, RED, 2.4) + put(star(8, GOLD), 80, 20),
        ),
    )
    + at(170, *[sit(0, heady=3, headrot=-6, eyes="dizzy", mouth="blep", over=stars(i / 6)) for i in range(2)]) * 5,
)

antic(
    "meditate",
    at(700, sit(0, eyes="closed", mouth="flat", arm=(82, 74, 76, 82), armL=(18, 74, 24, 82)))
    + at(
        420,
        *[
            sit(
                0,
                eyes="closed",
                mouth="smile",
                arm=(82, 74, 76, 82),
                armL=(18, 74, 24, 82),
                back=ell(50, 50, 40 + 3 * i, 38 + 3 * i, GOLD, 0, extra=f' fill-opacity="{(0.16, 0.24, 0.3)[i]}"'),
            )
            for i in (0, 1, 2, 1)
        ],
    )
    * 2
    + at(
        600,
        sit(
            0,
            eyes=("closed", "open"),
            mouth="smile",
            arm=(82, 74, 76, 82),
            armL=(18, 74, 24, 82),
            back=ell(50, 50, 40, 38, GOLD, 0, extra=' fill-opacity="0.16"'),
        ),
    )
    + at(900, sit(0, eyes="closed", mouth="smile", arm=(82, 74, 76, 82), armL=(18, 74, 24, 82))),
    path="FLOAT",
    during=(1, 9),
)

# ------------------------------------------------------------------ gadgets


def _hack(l, r, **hd):
    lap = (
        path("M27 88L31 64H69L73 88Z", STEEL, 2.6) + put(HEART, 50, 75, 0.9) + box_(24, 87, 52, 4.4, 2, "#8e97a8", 2.2)
    )
    return sit(
        0.1,
        heady=3,
        arm=(80, 66, 74, 62 + 5 * r),
        armL=(20, 66, 26, 62 + 5 * l),
        held=ell(50, 60, 26, 10, GREEN, 0, extra=' fill-opacity="0.28"'),
        over=lap,
        **{"look": (0, 2), "mouth": "flat", **hd},
    )


_type = [_hack(1, 0), _hack(0, 1)]
antic(
    "hacker",
    at(90, *_type) * 7
    + at(600, _hack(0, 0, look=(1.6, -2), eyes="half"))
    + at(80, *_type) * 8
    + at(500, _hack(0, 0, eyes="glare", look=(0, 1)))
    + at(
        200,
        sit(
            0.3,
            heady=-2,
            eyes="happy",
            mouth="grin",
            arm=(84, 40, 80, 22),
            armL=(20, 66, 26, 66),
            over=path("M27 88L31 64H69L73 88Z", STEEL, 2.6)
            + put(HEART, 50, 75, 0.9)
            + box_(24, 87, 52, 4.4, 2, "#8e97a8", 2.2),
        ),
    )
    + at(1100, _hack(0, 1, eyes="happy", mouth="grin", look=(0, 0))),
)

_phone = lambda x, y: put(box_(-5, -9, 10, 18, 2.4, INK, 2) + ell(-1.6, -5.4, 1.4, 1.4, SKY, 0.8), x, y, rot=12)
_flash = put(star(17, WHITE, 0), 85, 30) + put(star(9, GOLD, 0), 85, 30)
antic(
    "selfie",
    at(500, sit(0, look=(1.5, -1), headx=-2, arm=(86, 60, 84, 42), over=_phone(85, 32)))
    + at(
        500,
        sit(
            0.2, headrot=-10, headx=-2, eyes=("closed", "open"), mouth="blep", arm=(86, 60, 84, 42), over=_phone(85, 32)
        ),
    )
    + at(90, sit(0.2, headrot=-10, headx=-2, eyes=("closed", "open"), mouth="blep", arm=(86, 60, 84, 42), over=_flash))
    + at(600, sit(0.2, headrot=8, headx=-2, eyes="half", mouth="puff", arm=(86, 60, 84, 42), over=_phone(85, 32)))
    + at(90, sit(0.2, headrot=8, headx=-2, eyes="half", mouth="puff", arm=(86, 60, 84, 42), over=_flash))
    + at(700, sit(0, look=(1.4, 1.8), headx=2, headrot=6, mouth="flat", arm=(80, 72, 72, 66), over=_phone(72, 58)))
    + at(
        1200,
        sit(
            0,
            headx=2,
            headrot=6,
            eyes="heart",
            mouth="smile",
            arm=(80, 72, 72, 66),
            over=_phone(72, 58) + put(HEART, 88, 28, 0.9),
        ),
    ),
)


def _toaster(h, lever=0, **hd):
    """h: how far it still is inside."""
    o = head(50, 40 + h, eyes=hd.pop("eyes", "open"), **hd) if h < 40 else ""
    if h < 26:
        o = path(f"M35 {50.0 + h}Q50 {42.0 + h} 65 {50.0 + h}V74H35Z", B) + o
    o += (
        path("M20 91V72Q20 62 30 62H70Q80 62 80 72V91Z", STEEL, 2.8)
        + path("M30 67H70", o=2, stroke=WHITE)
        + box_(80, 70 + 10 * lever, 8, 5, 2, INK, 1.8)
        + ell(68, 82, 3.4, 3.4, RED if lever else "#6d7686", 1.6)
    )
    return o + path("M28 72V85M34 72V85", o=1.8, stroke="#8e97a8")


antic(
    "toaster",
    at(700, _toaster(12, mouth="flat"))
    + at(300, _toaster(22, 1, eyes="wide", mouth="meow"))
    + at(500, *[_toaster(60, 1) + lines(f"M42 56q{s} -4 0 -8M58 56q{s} -4 0 -8", WHITE, 1.6, 1.6) for s in (3, -3)]) * 2
    + at(110, _toaster(4, eyes="wide", mouth="yawn", ears=0.3), _toaster(-4, eyes="wide", mouth="yawn", ears=0.1))
    + at(200, _toaster(4, eyes="wide", mouth="meow"))
    + at(1300, _toaster(8, eyes="happy", mouth="blep") + lines("M26 40q3 -4 0 -8M74 40q3 -4 0 -8", WHITE, 1.6, 1.6)),
)

_bot = lambda k: (
    path("M16 91V84Q16 80 22 80H78Q84 80 84 84V91Z", INK, 2.6)
    + path("M22 84H78", o=1.6, stroke="#6d7686")
    + ell(78, 87, 2.2, 2.2, (GREEN, "#d8ffe0")[k], 0)
)
_ride = lambda k, **hd: g(sit(k * 0.5, **hd), dy=-9, cx=50, cy=91, sx=0.95, sy=0.95) + _bot(k)
antic(
    "roomba",
    at(200, *[_ride(k, eyes="half", mouth="flat", turn=3, look=(1.2, 0)) for k in (0, 1)]) * 6
    + at(200, *[_ride(k, eyes="closed", mouth="smile", turn=3) for k in (0, 1)]) * 4
    + at(700, _ride(0, eyes="happy", mouth="grin")),
    path="RIDE",
    during=(0, 20),
)


def _board(k, **hd):
    deck = (
        "".join(ell(x, 89, 3, 3, GOLD, 1.8) + ell(x + (1 if k else -1), 89, 0.9, 0.9, INK, 0) for x in (28, 70))
        + path("M10 78Q14 84 22 84H76Q84 84 90 77", o=6.4)
        + path("M10 78Q14 84 22 84H76Q84 84 90 77", o=3.4, stroke=VIOLET)
    )
    return g(crouch(0.3, 0.5 - k, **hd), dy=-8) + deck


antic(
    "skate",
    at(110, *[_board(k, eyes="wide", mouth="grin", ears=0.6) for k in (0, 1)]) * 11
    + at(700, sit(0.2, eyes=("closed", "open"), mouth="grin", arm=(84, 58, 82, 40))),
    path="RIDE",
    during=(0, 22),
)

# ------------------------------------------------------------------ food and drink

_sip = lambda **hd: sit(0, **hd)
_buzz = [
    g(
        sit(
            0.25 * j,
            eyes="huge",
            mouth="teeth",
            ears=0.1,
            arm=(80, 70, 74, 76),
            over=put(cup(), 82, 78) + lines(f"M34 12q{3 * j} -4 0 -8M66 12q{3 * j} -4 0 -8", WHITE, 1.6, 1.6),
        ),
        dx=1.2 * j,
    )
    for j in (-1, 1)
]
antic(
    "coffee",
    at(
        500,
        sit(0, eyes="half", mouth="flat", arm=(80, 72, 74, 78), over=put(cup(1), 82, 80)),
        sit(0, eyes="half", mouth="flat", arm=(80, 72, 74, 78), over=put(cup(-1), 82, 80)),
    )
    + at(
        700,
        sit(
            0,
            heady=-2,
            headrot=-6,
            eyes="closed",
            mouth="smile",
            arm=(84, 66, 68, 58),
            over=put(cup(), 60, 58, rot=-50),
        ),
    )
    + at(700, sit(0, eyes="closed", mouth="lick", arm=(80, 72, 74, 78), over=put(cup(), 82, 80)))
    + at(500, sit(0, eyes="huge", mouth="flat", arm=(80, 72, 74, 78), over=put(cup(), 82, 80)))
    + at(50, *_buzz) * 14
    + [("run", 2)]
    + at(250, sit(0, eyes="huge", mouth="pant", ears=0.4))
    + at(600, sit(0, eyes="huge", mouth="pant2", ears=0.4)),
    path="ZOOM",
    during="run",
)

_splat = "#ff8fc0"


def _gum(r, **hd):
    return sit(
        0,
        **hd,
        over=ell(50, 47 + r * 0.35, r, r * 0.94, _splat, 2, extra=' fill-opacity="0.92"')
        + ell(50 - r * 0.4, 47 - r * 0.1, r * 0.2, r * 0.16, WHITE, 0)
        if r
        else "",
    )


antic(
    "gum",
    at(200, sit(0, mouth="puff", eyes="half"), sit(0, mouth="flat", eyes="half")) * 3
    + at(300, _gum(4, eyes="open"), _gum(8, eyes="open"), _gum(13, eyes="cross"), _gum(18, eyes="cross", ears=0.2))
    + at(900, _gum(23, eyes="roll", ears=0.4))
    + at(
        130,
        sit(
            0,
            eyes="squint",
            mouth="flat",
            ears=0.8,
            over=put(star(30, _splat, 2), 50, 42) + put(star(14, WHITE, 0), 50, 42),
        ),
    )
    + at(
        1300,
        sit(
            0,
            eyes="wide",
            mouth="flat",
            ears=0.4,
            over=path(
                "M30 42q4 -8 10 -2q6 -6 10 0q8 -6 12 1q8 0 7 6q-2 8 -9 5q-5 7 -11 2q-7 4 -10 -2q-10 1 -9 -10Z",
                _splat,
                1.8,
                extra=' fill-opacity="0.93"',
            ),
        ),
    )
    + at(500, sit(0, eyes="closed", mouth="lick")),
)

antic(
    "fish",
    at(500, sit(0, look=(1, -2), mouth="lick", arm=(82, 44, 70, 20), over=put(food(), 70, 30, 1.2, 90)))
    + at(
        300,
        sit(
            0,
            heady=2,
            headrot=-10,
            eyes="closed",
            mouth="yawn",
            arm=(80, 40, 58, 16),
            over=put(food(), 54, 32, 1.2, 100),
        ),
    )
    + at(260, *[sit(0, eyes=e, mouth="puff", arm=(80, 60, 62, 48)) for e in ("closed", "happy", "closed")])
    + at(1000, sit(0, eyes="half", mouth="smile", arm=(84, 56, 78, 44), over=put(food(True), 78, 34, 1.2, 90)))
    + at(260, sit(0, eyes="wide", mouth="puff"))
    + at(
        700,
        sit(
            0,
            heady=-2,
            eyes="closed",
            mouth="meow",
            over=ell(66, 34, 3.4, 3.4, SKY, 1.3) + ell(74, 26, 5, 5, SKY, 1.4) + ell(84, 14, 3, 3, SKY, 1.2),
        ),
    )
    + at(500, sit(0, eyes="happy", mouth="blep")),
)

_tub = (
    path("M30 66H70L66 91H34Z", WHITE, 2.6)
    + path("M37 67l1.6 23h5L43 67ZM50 67v23h5l1.4 -23ZM63 67l-2.4 23h4.4L69 67Z", RED, 0)
    + path("M30 66H70L66 91H34Z", "none", 2.6)
)
_corn = "".join(ell(x, y, 5, 4.4, "#fff6cf", 1.6) for x, y in ((35, 65), (43, 62), (51, 64), (58, 61), (65, 65)))
_eyes = A.eyes[1] + 0.5  # where they are, next to the cat's
_specs = put(
    box_(-16, -6, 14, 11, 2, RED, 2) + box_(2, -6, 14, 11, 2, "#3f7bff", 2) + path("M-2.4 -2h4.8", o=2.4),
    50,
    37 + _eyes,
)


def _movie(paw, mouth, look=(0, 0)):
    return sit(
        0,
        mouth=mouth,
        look=look,
        held=_corn + _tub,
        arm=((80, 62, 64, 60), (82, 58, 60, 50))[paw],
        over=_specs + (ell(56, 47, 3.6, 3.2, "#fff6cf", 1.4) if paw else ""),
    )


antic(
    "popcorn",
    (
        at(300, _movie(0, "flat"))
        + at(250, _movie(1, "meow"))
        + at(200, _movie(0, "puff"), _movie(0, "smile"), _movie(0, "puff"))
    )
    * 3
    + at(
        500, sit(0, mouth="yawn", ears=0.3, held=_corn + _tub, arm=(84, 58, 82, 40), armL=(16, 58, 18, 40), over=_specs)
    )
    + at(900, _movie(0, "grin")),
)

_bowl = (
    path("M66 79H98L93 91H71Z", SKY, 2.4)
    + ell(82, 79, 16, 3.4, "#3f6f9c", 2.4)
    + put(A.food(False) if A.food else fish(WHITE), 82, 86, 0.5)
)
antic(
    "hungry",
    at(700, sit(0, left=True, look=(1.5, 1.8), headx=3, mouth="flat", over=_bowl))
    + at(
        200,
        *[
            sit(0, left=True, look=(1.5, 1.8), headx=3, mouth="flat", arm=(80, 66, 78, 75 + 4 * j), over=_bowl)
            for j in (0, 1)
        ],
    )
    * 4
    + at(1400, sit(0, left=True, eyes="big", mouth="frown", ears=0.5, headrot=6, over=_bowl))
    + at(260, sit(0, left=True, eyes="big", mouth="meow", ears=0.5, headrot=6, over=_bowl))
    + at(1100, sit(0, left=True, eyes="big", mouth="frown", ears=0.5, headrot=6, over=_bowl)),
)


def _tank(k):
    return put(
        ell(0, 0, 15, 13.4, "#cfefff", 2.6)
        + path(f"M-14.4 -3Q-7 {-6 if k else -1} 0 -3T14.4 -3Q15 13 0 12.6Q-15 13 -14.4 -3Z", "#7cc8f5", 0)
        + put(fish(), (-2, 2)[k], 3, 0.72, flip=bool(k))
        + path("M-9 -11.6Q0 -8.6 9 -11.6", o=3.4)
        + ell(0, 0, 15, 13.4, "none", 2.6),
        81,
        77,
    )


antic(
    "fishbowl",
    at(350, *[sit(0, left=True, look=(1.5, 1.6), headx=3, eyes="wide", mouth="flat", over=_tank(k)) for k in (0, 1)])
    * 2
    + at(300, sit(0, left=True, look=(1.5, 1.6), headx=3, eyes="wide", mouth="lick", over=_tank(0)))
    + at(
        260, sit(0, left=True, look=(1.5, 1.6), headx=4, eyes="wide", mouth="blep", over=_tank(1), arm=(80, 46, 80, 62))
    )
    + at(
        300,
        sit(
            0,
            left=True,
            headx=4,
            eyes="wide",
            mouth="blep",
            over=_tank(0) + drop(66, 54) + drop(94, 52),
            arm=(80, 46, 80, 70),
        ),
    )
    + at(
        260,
        sit(
            0,
            left=True,
            headx=-4,
            headrot=-8,
            eyes="squint",
            mouth="teeth",
            ears=1,
            over=_tank(1) + drop(66, 50, 1.3) + drop(58, 24, 1.2) + drop(76, 34, 1.3) + drop(88, 44),
        ),
    )
    + at(
        1100,
        sit(
            0,
            left=True,
            eyes="half",
            mouth="flat",
            ears=0.8,
            over=_tank(0) + drop(34, 50) + drop(62, 52) + drop(50, 58),
        ),
    )
    + at(500, sit(0, left=True, eyes="closed", mouth="frown", ears=0.8, over=_tank(1) + drop(34, 54) + drop(62, 56))),
)

# ------------------------------------------------------------------ dressing up

_cool = lambda y, **hd: sit(
    0, mouth=hd.pop("mouth", "flat"), over=put(shades(), 50, y + _eyes) + hd.pop("extra", ""), **hd
)
antic(
    "cool",
    at(500, sit(0, eyes="half", mouth="flat"))
    + at(120, _cool(-2), _cool(8), _cool(18), _cool(28))
    + at(500, _cool(37))
    + at(
        1000,
        sit(0, headrot=-8, mouth="smile", over=g(put(shades(), 50, 37 + _eyes), -8, 50, 37) + put(star(7), 68, 28)),
    )
    + at(260, _cool(39, heady=2, mouth="smile"), _cool(37, mouth="smile")) * 2
    + at(900, _cool(41, mouth="grin", eyes="half", look=(0, -1.5))),
)

_sheet = lambda dx=0, m=0: (
    path(
        f"M50 {8.0}C{74 + dx} 8 {76 + dx} 40 {80 + dx} 90Q{74 + dx} 84 {68 + dx} 90Q{61 + dx} 84 {55 + dx} 90Q{49 + dx} 84 {43 + dx} 90Q{36 + dx} 84 {30 + dx} 90Q{25 + dx} 85 {20 + dx} 90C{24 + dx} 40 {26 + dx} 8 50 8Z",
        WHITE,
        3,
    )
    + ell(41, 38, 4.4, 6.4, INK, 0)
    + ell(59, 38, 4.4, 6.4, INK, 0)
    + (ell(50, 54, 6, 7.4, INK, 0) if m else ell(50, 51, 2.4, 2.4, INK, 0))
)
antic(
    "ghost",
    at(220, _sheet(0), _sheet(3), _sheet(0), _sheet(-3)) * 3
    + at(900, g(_sheet(0, 1), cx=50, cy=91, sx=1.08, sy=1.06))
    + at(220, _sheet(3), _sheet(-3))
    + at(
        1200,
        sit(
            0, eyes="half", mouth="blep", back="", over=path("M14 91Q18 80 32 84Q50 78 68 84Q84 80 88 91Z", WHITE, 2.8)
        ),
    ),
    path="FLOAT",
    during=(0, 15),
)


def _bag(r, eyes=None):
    o = g(
        path("M28 14L72 12L75 55L26 56Z", "#c99a62", 2.8)
        + path("M28 14l5 4l5 -4.4l5 4.4l6 -4.6l6 4.6l5 -4.6l6 4l6 -5", "none", 1.8)
        + path("M34 24V50M66 22V50", o=1.2, stroke="#a5784a")
        + (
            "".join(
                ell(x, 36, 6, 6.6, INK, 1.6)
                + (ell(x, 36, 3.6, 4.4, Y, 0) + ell(x + eyes, 36.4, 2, 2.8, "#17131c", 0) if eyes is not None else "")
                for x in (41, 60)
            )
            if eyes is not None
            else ""
        ),
        r,
        50,
        56,
    )
    return sit(
        r / 40, headx=r * 0.3, over=o, arm=(84, 60, 86, 56) if r > 0 else None, armL=(16, 60, 14, 56) if r < 0 else None
    )


antic(
    "bag",
    at(600, _bag(0))
    + at(300, _bag(-9), _bag(0), _bag(9), _bag(0)) * 2
    + at(120, _bag(-4), _bag(4)) * 3
    + at(700, _bag(0, 0))
    + at(500, _bag(0, -1.6), _bag(0, 1.6))
    + at(900, _bag(0, 0)),
)

_top = lambda x, y, rot=0: put(
    path("M-9 0V-14H9V0Z", INK, 2.4, "#101018")
    + path("M-9 -3H9", o=3.4, stroke=RED)
    + path("M-14 0H14", o=4.4, stroke=INK)
    + path("M-14 1.6H14", o=1.6, stroke="#101018"),
    x,
    y,
    1,
    rot,
)
_wand = lambda x, y: (
    path(f"M{x} {y}l12 -10", o=4.4, stroke="#101018") + path(f"M{x + 9.5} {y - 8.0}l2.5 -2", o=3, stroke=WHITE)
)
antic(
    "magic",
    at(500, sit(0, left=True, look=(1.4, 1.8), headx=2, over=put(_top(0, 0), 82, 77, rot=180) + ""))
    + at(
        170,
        *[
            sit(
                0,
                left=True,
                look=(1.4, 1.8),
                headx=2,
                arm=(76, 60, 68, 58 + 5 * j),
                over=put(_top(0, 0), 82, 77, rot=180)
                + _wand(69, 56 + 5 * j)
                + put(star(4), 86, 54 - 8 * j)
                + put(star(3, SKY), 94, 62),
            )
            for j in (0, 1)
        ],
    )
    * 4
    + at(160, sit(0, left=True, eyes="squint", ears=0.6, over=put(_top(0, 0), 82, 77, rot=180) + puff(82, 66, 1.7)))
    + at(
        1000,
        sit(
            0,
            left=True,
            eyes="wide",
            look=(1.4, 0.8),
            mouth="meow",
            over=put(mouse(1), 82, 76, 1.2, flip=True) + put(_top(0, 0), 82, 77, rot=180),
        ),
    )
    + at(
        900,
        sit(
            0,
            left=True,
            eyes="happy",
            mouth="grin",
            arm=(84, 56, 80, 38),
            over=put(mouse(), 82, 76, 1.2) + put(_top(0, 0), 82, 77, rot=180) + put(star(5), 92, 24),
        ),
    ),
)


def _mirror(face):
    small = g(head(0, 0, **face), dx=82, dy=60, cx=0, cy=0, sx=0.42, sy=0.42)
    return (
        path("M82 78V88M72 90H92", o=6)
        + path("M82 78V88M72 90H92", o=2.8, stroke=GOLD)
        + ell(82, 60, 14.5, 18.5, "#d9f1ff", 0)
        + small
        + ell(82, 60, 14.5, 18.5, "none", 5.6)
        + path("M82 41.5a14.5 18.5 0 1 1 -0.1 0", o=2.6, stroke=GOLD)
    )


def _vain(ms, **hd):
    return [
        (
            sit(
                0,
                left=True,
                headx=-3,
                over=_mirror({k: v for k, v in hd.items() if k in ("eyes", "mouth", "ears")}),
                **{"turn": 2, "look": (1.4, 0.6), **hd},
            ),
            ms,
        )
    ]


antic(
    "mirror",
    _vain(700, eyes="open", mouth="flat")
    + _vain(500, eyes="wide", mouth="flat", ears=0.3)
    + _vain(900, eyes="glare", mouth="teeth", ears=0.9)
    + _vain(300, eyes="wide", mouth="meow", ears=0.4)
    + _vain(700, eyes="open", mouth="smile")
    + _vain(900, eyes="heart", mouth="smile")
    + _vain(800, eyes=("open", "closed"), mouth="blep"),
)

antic(
    "moonwalk",
    at(95, *[side((-i / 8) % 1, 8, 5, 0, eyes="half", mouth="smile", turn=4) + hat(66, 32, -8) for i in range(8)]) * 4
    + at(900, sit(0, eyes="half", mouth="smile", arm=(82, 46, 66, 20), over=hat(50, 21, 8) + put(star(5), 84, 16))),
    path="BACK",
    during=(0, 32),
)

# ------------------------------------------------------------------ mishaps


def _cloud(rain=None):
    o = (
        ell(34, 9, 10, 6.6, STEEL, 2)
        + ell(66, 9, 10, 6.6, STEEL, 2)
        + ell(50, 7.4, 15, 7.4, STEEL, 2)
        + ell(50, 10.4, 22, 4, STEEL, 0)
    )
    if rain is not None:
        o += lines(
            "".join(
                f"M{x} {y + 7 * rain}l-1.6 5" for x, y in ((22, 22), (28, 44), (36, 18), (64, 19), (73, 40), (79, 24))
            ),
            SKY,
            1.8,
            1.2,
        )
    return o


_wet = lambda r, **hd: g(sit(0, ears=0.7, heady=6, **hd), cx=50, cy=91, sx=1, sy=0.94) + _cloud(r)
_brolly = (
    path("M78 64V20", o=4)
    + path("M78 64V20", o=1.8, stroke=WOOD)
    + path(
        "M8 24Q14 4 50 3Q88 4 94 24Q86 19 79 24Q71 19 64 24Q57 19 50 24Q43 19 36 24Q28 19 22 24Q15 19 8 24Z", RED, 2.6
    )
)
_dry = lambda r, **hd: (
    g(sit(0, heady=6, arm=(84, 72, 78, 64), over="", **hd), cx=50, cy=91, sx=1, sy=0.86)
    + _brolly
    + lines("".join(f"M{x} {y + 8 * r}l-1.4 5" for x, y in ((6, 34), (4, 60), (95, 36), (97, 62))), SKY, 1.8, 1.2)
)
antic(
    "rain",
    at(700, _wet(None, eyes="roll", mouth="flat"))
    + at(130, *[_wet(r, eyes="closed", mouth="frown") for r in (0, 1)]) * 5
    + at(130, *[_wet(r, eyes="half", mouth="flat") for r in (0, 1)]) * 6
    + at(130, *[_dry(r, eyes="happy", mouth="smile") for r in (0, 1)]) * 7,
)

_string = lambda x=78: (
    lines(f"M{x} 46Q{x + 3} 36 {x} 27", WHITE, 1.2, 1.4)
    + ell(x, 15, 10, 12, RED, 2.4)
    + ell(x - 3.4, 10, 2.2, 3.4, WHITE, 0, 20, ' fill-opacity="0.8"')
    + path(f"M{x - 2} 28h4l-2 -2.6Z", RED, 1.4)
)
_dangle = lambda r, **hd: g(sit(r / 20, headx=-5, heady=4, arm=(80, 60, 78, 48), **hd), r, 78, 48) + _string()
antic(
    "balloon",
    at(700, sit(0, headx=-4, heady=3, look=(1.4, -2), arm=(80, 60, 78, 48)) + _string())
    + at(
        230,
        _dangle(4, eyes="wide", mouth="flat", look=(0, 2.4)),
        _dangle(0, eyes="wide", mouth="meow", look=(0, 2.4)),
        _dangle(-4, eyes="happy", mouth="grin"),
        _dangle(0, eyes="happy", mouth="smile"),
    )
    * 3
    + at(
        150,
        sit(
            0,
            headx=-5,
            heady=4,
            eyes="wide",
            mouth="meow",
            arm=(80, 60, 78, 48),
            over=put(star(16, WHITE, 1.6), 78, 16),
        ),
    )
    + at(330, sit(0, eyes="huge", mouth="yawn", ears=0, arm=(86, 50, 84, 28), armL=(14, 50, 16, 28)))
    + at(260, squash(sit(0, eyes="squint", mouth="teeth", ears=1), 1.1, 0.5))
    + at(170, *[sit(0, heady=2, eyes="dizzy", mouth="blep", over=stars(i / 6)) for i in range(2)]) * 5,
    path="BALLOON",
    during=(1, 15),
)

_cuke = path("M70 86Q83 81 96 86Q97 91 83 91Q69 91 70 86Z", "#4f9d46", 2.4) + path(
    "M75 86.4h.1M81 85.4h.1M87 87h.1M91 86h.1", o=1.8, stroke="#a8dd8c"
)
_scare = g(
    sit(
        0,
        eyes="huge",
        mouth="yawn",
        ears=0.2,
        arm=(88, 56, 88, 36),
        armL=(12, 56, 12, 36),
        back=path(
            "M50 48L30 50L36 56L24 62L32 67L20 74L30 79L22 87L40 90H60L78 87L70 79L80 74L68 67L76 62L64 56L70 50Z",
            B,
            2.8,
        ),
    ),
    dy=-4,
)
antic(
    "cucumber",
    at(700, sit(0, left=True, look=(-1.4, 0), headx=-2))
    + at(
        600,
        sit(0, left=True, look=(-1.4, 0), headx=-2, over=_cuke),
        sit(0, left=True, eyes="closed", headx=-1, over=_cuke),
    )
    + at(500, sit(0, left=True, look=(1.5, 1.8), headx=2, over=_cuke))
    + at(350, sit(0, left=True, eyes="huge", mouth="flat", look=(1.6, 2), headx=2, ears=0.3, over=_cuke))
    + at(520, _scare)
    + at(700, crouch(1, 0.6, eyes="huge", mouth="teeth", ears=1))
    + at(700, sit(0, eyes="half", mouth="flat")),
    path="SCARE",
    during=(5, 6),
)

_heave = lambda k, m: crouch(0.5 + 0.5 * k, 0.2 * k, eyes="squint", mouth=m, ears=0.8, rot=6 + 8 * k)
_fur = A.lump or put(
    path("M-7 0q-2 -8 7 -8q9 0 7 8Z", B, 2) + path("M-4 -3l3 1M1 -6l1 3M4 -3l-2 1", o=1.2, stroke=S), 92, 91
)
antic(
    "hairball",
    at(210, _heave(0, "smile"), _heave(1, "yawn")) * 4
    + at(500, _heave(1, "yawn") + _fur)
    + at(900, crouch(0.4, eyes="open", mouth="flat", look=(1.4, 2)) + _fur)
    + at(1100, crouch(0.2, 0.5, eyes="happy", mouth="smile") + _fur),
)

_melt = lambda sx, sy, **hd: squash(sit(0, **hd), sx, sy)
_pool = (
    path("M4 91Q3 82 18 81Q26 76 40 78Q60 74 74 79Q95 80 96 91Z", B)
    + path("M14 90Q28 84 46 88", o=2.6, stroke=S)
    + g(head(50, 80, eyes="half", mouth="smile", ears=0.9), cx=50, cy=91, sx=1.1, sy=0.56)
)
antic(
    "liquid",
    at(500, sit(0, eyes="half", mouth="flat"))
    + at(
        170,
        _melt(1.03, 0.86, eyes="half", mouth="flat", ears=0.4),
        _melt(1.07, 0.68, eyes="half", mouth="flat", ears=0.7),
        _melt(1.1, 0.5, eyes="half", mouth="smile", ears=0.9),
    )
    + at(1500, _pool)
    + at(300, _pool + ell(70, 70, 2.6, 2.6, B, 1.6))
    + at(900, _pool)
    + at(
        140,
        _melt(1.1, 0.5, eyes="wide", mouth="flat", ears=0.9),
        _melt(1.03, 0.86, eyes="wide", mouth="flat", ears=0.4),
        _melt(0.9, 1.04, eyes="wide", mouth="meow"),
    )
    + at(500, sit(0, eyes="happy", mouth="grin")),
)

_flip = lambda r, **hd: g(
    sit(r / 30, arm=(76, 74, 64, 60), armL=(24, 74, 36, 60), ears=A.upended, **hd), 180 + r, 50, 52
)
antic(
    "headstand",
    at(500, crouch(0.6, 0.4, eyes="open", mouth="smile"))
    + at(
        400,
        _flip(-6, eyes="open", mouth="smile"),
        _flip(5, eyes="wide", mouth="flat"),
        _flip(-3, eyes="wide", mouth="teeth"),
    )
    + at(120, _flip(9, eyes="wide", mouth="teeth"), _flip(-9, eyes="wide", mouth="teeth")) * 4
    + at(300, *[upside(i / 6, eyes="dizzy", mouth="blep") for i in (0, 2, 4)])
    + at(700, upside(0, eyes="half", mouth="blep")),
)


def _saucer(y, beam=0.0, x=50, tilt=0):
    o = (
        path(
            f"M{x - 12} {y + 5}L{x - 12 - 22 * beam} 91H{x + 12 + 22 * beam}L{x + 12} {y + 5}Z",
            "#d8ffb0",
            0,
            extra=' fill-opacity="0.5"',
        )
        if beam
        else ""
    )
    return o + g(
        ell(x, y - 4, 11, 8.6, "#bfeaff", 2.2)
        + ell(x, y - 5, 3.6, 4, GREEN, 1.2)
        + ell(x - 1.4, y - 5.6, 0.8, 1.1, INK, 0)
        + ell(x + 1.4, y - 5.6, 0.8, 1.1, INK, 0)
        + ell(x, y + 1.6, 25, 5.6, STEEL, 2.4)
        + "".join(ell(x + i * 9, y + 2.6, 1.8, 1.5, GOLD, 0) for i in (-2, -1, 0, 1, 2)),
        tilt,
        x,
        y,
    )


_beamed = lambda s, y, r: g(
    g(sit(0, eyes="huge", mouth="meow", arm=(86, 56, 86, 40), armL=(14, 56, 14, 40)), cx=50, cy=91, sx=s, sy=s),
    r,
    50,
    91 - 40 * s,
    dy=y,
)
antic(
    "ufo",
    at(
        130,
        g(crouch(1, eyes="open", look=(0, -2)), dx=0) + _saucer(12, 0, 70, -12),
        crouch(1, eyes="wide", look=(0, -2)) + _saucer(12, 0, 60, -6),
    )
    + at(700, crouch(1, eyes="roll", mouth="flat") + _saucer(12))
    + at(300, crouch(1, eyes="huge", mouth="meow", ears=0.4) + _saucer(12, 1))
    + at(
        160,
        _saucer(12, 1) + _beamed(0.7, -8, 8),
        _saucer(12, 1) + _beamed(0.52, -22, -10),
        _saucer(12, 1) + _beamed(0.34, -40, 14),
        _saucer(12, 1) + _beamed(0.16, -62, -10),
    )
    + at(500, _saucer(12))
    + at(110, _saucer(12, 0, 52, 8), _saucer(12, 0, 48, -8)) * 5
    + at(
        160,
        _saucer(12, 1) + _beamed(0.16, -62, -10),
        _saucer(12, 1) + _beamed(0.34, -40, 14),
        _saucer(12, 1) + _beamed(0.52, -22, -10),
        _saucer(12, 1) + _beamed(0.7, -8, 8),
    )
    + at(130, crouch(1, eyes="huge", mouth="flat") + _saucer(12, 0, 70, 12))
    + at(
        1300,
        sit(
            0,
            eyes="dizzy",
            mouth="blep",
            over=lines("M42 18Q38 8 34 6M58 18Q62 8 66 6", GREEN, 2, 2)
            + ell(34, 6, 3, 3, GREEN, 1.6)
            + ell(66, 6, 3, 3, GREEN, 1.6),
        ),
    )
    + at(
        700,
        sit(
            0,
            eyes="half",
            mouth="flat",
            over=lines("M42 18Q38 8 34 6M58 18Q62 8 66 6", GREEN, 2, 2)
            + ell(34, 6, 3, 3, GREEN, 1.6)
            + ell(66, 6, 3, 3, GREEN, 1.6),
        ),
    ),
)


def _cast(rod, end, **hd):
    """Fishing off the edge. rod: its tip; end: what hangs from it, and where."""
    x, y, what = end
    return sit(
        0,
        left=True,
        headx=-3,
        arm=(78, 74, 66, 68),
        over=path(f"M60 72Q72 48 {rod[0]} {rod[1]}", o=4.4)
        + path(f"M60 72Q72 48 {rod[0]} {rod[1]}", o=2, stroke=WOOD)
        + lines(f"M{rod[0]} {rod[1]}L{x} {y}", WHITE, 1, 1.2)
        + what,
        **{"look": (1.5, 1), "mouth": "flat", **hd},
    )


_hole = ell(89, 90, 9, 2.8, "#3d8fd1", 2)
_boot = put(path("M-5 -9H3V0Q10 1 10 6V8H-5Z", "#8a5a34", 2.2) + path("M-5 -5H3", o=1.4), 90, 40)
_bob = lambda y: _hole + ell(89, y, 2.6, 2.6, RED, 1.4)
antic(
    "fishing",
    at(500, _cast((88, 40), (89, 86, _bob(87))), _cast((88, 40), (89, 86, _bob(85)))) * 3
    + at(900, _cast((88, 40), (89, 86, _bob(87)), eyes="half"))
    + at(110, _cast((88, 50), (89, 88, _bob(90)), eyes="wide"), _cast((86, 46), (89, 88, _bob(88)), eyes="wide")) * 4
    + at(1300, _cast((86, 22), (90, 31, _boot), eyes="wide", mouth="flat", look=(1.6, 0)))
    + at(1100, _cast((86, 22), (90, 31, _boot), eyes="half", mouth="frown", look=(0, 0), ears=0.5)),
)

_mitts = lambda a, c, **hd: crouch(0.55, 0.3 * (a - c), **{"eyes": "happy", "mouth": "smile", **hd})
_pillow = lambda a, c: (
    path(f"M44 91Q40 80 50 81Q58 {82 + 3 * a} 66 81Q74 {82 + 3 * c} 84 81Q95 80 91 91Z", VIOLET, 2.6)
    + path("M52 87q4 2 8 0M74 87q4 2 8 0", o=1.4, stroke="#8a63cf")
)
_dough = [
    _mitts(a, 1 - a)
    + leg(58, 76, 56 + 2 * a, 84 + 3 * a)
    + leg(64, 76, 76, 87 - 3 * a)
    + _pillow(a, 1 - a)
    + (put(HEART, 90, 34 - 5 * a, 0.9 + 0.1 * a))
    for a in (0, 1)
]
antic("knead", at(260, *_dough) * 6 + at(900, _mitts(0, 0, eyes="closed", mouth="blep") + _pillow(0, 0)))

# ------------------------------------------------------------------ classics

antic(
    "roll",
    at(
        120,
        *[
            upside(
                i / 6, eyes=("happy", "happy", "open", "open", "happy", "happy")[i], mouth="smile" if i % 3 else "meow"
            )
            for i in range(6)
        ],
    )
    * 4,
)
antic(
    "mug",
    [
        (sit(i / 7, headx=1, turn=t, look=(lx, 0), eyes=e, mouth=m, arm=a, over=o), ms)
        for i, (t, lx, e, m, a, o, ms) in enumerate(
            (
                (4, 1.2, "open", "flat", None, mug(80, 91), 500),
                (0, 0, "half", "flat", None, mug(80, 91), 700),
                (4, 1.2, "half", "flat", (72, 72, 70, 80), mug(80, 91), 350),
                (0, 0, "half", "flat", (74, 72, 73, 80), mug(84, 91, 6), 600),
                (0, 0, "half", "flat", (76, 72, 77, 80), mug(88, 92, 18), 900),
                (5, 1.3, "wide", "smile", (80, 72, 82, 78), mug(93, 97, 62), 260),
                (0, 0, "happy", "smile", None, "", 900),
            )
        )
    ],
)


def _boxed(h, paws, lx=0, **hd):
    """Only what shows above the box: the head, sunk h below its peak, and paws on the rim."""
    o = box(False)
    if h < 30:
        o += path(f"M36 {48.0 + h}Q50 {38.0 + h} 64 {48.0 + h}V72H36Z", B)
    o += head(50, 44 + h, turn=2 * lx, look=(lx, 0), **hd) + box()
    if paws:
        for x in (36, 64):
            o += ell(x, 68, 5.2, 4.4, A.hand)
    return o


antic(
    "box",
    at(500, _boxed(17, False, eyes="wide", ears=0.2))
    + at(200, _boxed(9, True))
    + at(500, _boxed(4, True, -1.2), _boxed(4, True, 1.2))
    + at(300, _boxed(1, True, eyes="happy"))
    + at(600, _boxed(0, True, eyes="happy", mouth="meow"))
    + at(200, _boxed(6, True, eyes="half"))
    + at(700, _boxed(17, False, eyes="wide", ears=0.2)),
)
_woozy = at(
    170, *[sit(0, heady=2, headrot=5 * (1 - 2 * i), eyes="dizzy", mouth="blep", over=stars(i / 6)) for i in range(2)]
)
antic("spin", [("run", 7)] + _woozy * 5, path="SPIN", during="run")
antic(
    "zoomies",
    at(80, crouch(1, 0.8, eyes="huge", ears=0.4), crouch(1, -0.8, eyes="huge", ears=0.4)) * 6
    + [("run", 8)]
    + at(900, sit(0, eyes="wide", mouth="smile")),
    path="ZOOM",
    during="run",
)

# ------------------------------------------------------------------ asleep

_dream = lambda b, art: loaf(b, mouth="smile") + bubble(80, 20, art)
dream("dream_fish", at(420, *[_dream(b, put(food(), 78 + 3 * i, 20, 0.95)) for i, b in enumerate((0, 1.4, 0.6))]) * 3)
dream(
    "dream_mouse",
    at(300, *[_dream(b, put(mouse(), 76 + 4 * i, 25, 0.95)) for i, b in enumerate((0, 1.4, 0.6))]) * 3
    + at(300, loaf(0, mouth="lick")) * 2,
)
dream(
    "snot",
    at(
        420,
        *[
            loaf(b, mouth="smile") + ell(70 + r * 0.7, 74 - r * 0.2, r, r, "#cfefff", 1.5, extra=' fill-opacity="0.85"')
            for b, r in ((0, 3), (0.8, 7), (1.6, 11), (0.8, 7))
        ],
    )
    * 2
    + at(120, loaf(0, mouth="smile") + put(star(9, WHITE, 1.3), 76, 72))
    + at(600, loaf(0, "wide", mouth="flat"))
    + at(400, loaf(0, "half", mouth="flat")),
)
