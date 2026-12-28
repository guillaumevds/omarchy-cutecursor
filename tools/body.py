"""The parts of an animal, and the poses they make. See draw.py.

As they stand here they make a cat. animals.py has the others: `A` is the one
being drawn, and any function marked @own steps aside for its own version.
"""

import functools
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL, COLS = 100, 12  # a drawing is so many units wide and high; a sheet so many drawings wide
TAU = 2 * math.pi
A = None  # the animal being drawn

# The placeholder colors, which are swapped for those of a coat later.
with open(f"{ROOT}/Coats.js") as coats:
    ROLES = json.loads(re.search(r"var roles = (\{.*?\})", coats.read(), re.S)[1])
L, B, W, P, S, H, E, N, Y, C, T = ROLES.values()  # line, body, belly, paw, stripe, patch, ear, nose, eye, collar, tip
WHITE, BLUSH, TONGUE = "#ffffff", "#ff8fa3", "#ff7d92"
OL = 3.0  # outline width
DARK, MOUTH = "#17131c", "#7a2a3c"


def own(part):
    """Lets an animal have its own version of a part, by a method of the same name."""

    @functools.wraps(part)
    def choose(*a, **k):
        return getattr(A, part.__name__, part)(*a, **k)

    choose.usual = part
    return choose


# ------------------------------------------------------------------ SVG


def f(v):
    """A number, no longer than it needs to be."""
    return f"{v:.1f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)


def ell(x, y, rx, ry, fill, o=OL, rot=0, extra=""):
    """An ellipse; o is the width of its outline."""
    t = f' transform="rotate({f(rot)} {f(x)} {f(y)})"' if rot else ""
    s = f' stroke="{L}" stroke-width="{f(o)}"' if o else ""
    return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{fill}"{s}{t}{extra}/>'


def path(d, fill="none", o=OL, stroke=L, extra="", cap="round"):
    d = re.sub(r"-?\d+\.\d+", lambda m: f(float(m[0])), d)
    s = f' stroke="{stroke}" stroke-width="{f(o)}" stroke-linecap="{cap}" stroke-linejoin="round"' if o else ""
    return f'<path d="{d}" fill="{fill}"{s}{extra}/>'


def tube(d, w, fill):
    """A thick line with an outline: a limb, or a tail."""
    return path(d, o=w + 2 * OL * 0.9) + path(d, o=w, stroke=fill)


def g(content, rot=0, cx=0, cy=0, dx=0, dy=0, sx=1, sy=1):
    """Scaled and turned around cx, cy, then moved by dx, dy."""
    t = []
    if dx or dy:
        t.append(f"translate({f(float(dx))} {f(float(dy))})")
    if rot:
        t.append(f"rotate({f(float(rot))} {f(float(cx))} {f(float(cy))})")
    if sx != 1 or sy != 1:
        t.append(
            f"translate({f(float(cx))} {f(float(cy))}) scale({sx:.3g} {sy:.3g}) translate({f(-float(cx))} {f(-float(cy))})"
        )
    return f'<g transform="{" ".join(t)}">{content}</g>' if t else content


# ------------------------------------------------------------------ parts


def inside(points, r):
    """Keeps a line r thick to either side within the cell, and off the floor."""
    return [(max(r - 3.5, min(103.5 - r, x)), min(92.5 - r * 0.5, y)) for x, y in points]


@own
def tail(x, y, c1, c2, end, w=6.5):
    c1, c2, end = inside((c1, c2, end), 6)
    d = f"M{x} {y}C{c1[0]} {c1[1]} {c2[0]} {c2[1]} {end[0]} {end[1]}"
    return tube(d, w, B) + path(f"M{end[0]} {end[1]}l0.1 0.1", o=w, stroke=T)


@own
def leg(hx, hy, px, py, far=False, bend=0.0, w=8.0):
    kx, ky = (hx + px) / 2 + bend, (hy + py) / 2
    d = f"M{hx} {hy}Q{kx} {ky} {px} {py - 3.5}"
    s = path(d, o=w + 5) + ell(px + 1.2, py - 3.6, 5.4, 4, P)
    s += path(d, o=w, stroke=A.limb)
    s += ell(px + 1.2, py - 3.6, 4, 2.6, P, 0)
    if far:
        s += path(d, o=w, stroke="#000000", extra=' stroke-opacity="0.13"')
    return s


@own
def ears_(flat, tx):
    """Behind the head; flat is 0 for up .. 1 for laid back."""
    o = ""
    for side in (-1, 1):
        bx = side * 13
        tipx, tipy = side * (17 + 5 * flat), -27 + 12 * flat
        d = f"M{bx - 8.5} {-9.0}Q{tipx - 3} {tipy - 1} {tipx} {tipy}Q{tipx + 3} {tipy} {bx + 8.0} {-5.0}Z"
        o += path(d, H if side == 1 else B)
        ix, iy = tipx * 0.97, tipy + 6
        o += path(f"M{bx - 3.6} {-11.0}L{ix} {iy}L{bx + 4.0} {-9.0}Z", E, 1.6, E)
    return o


@own
def skull():
    return ell(0, 0, 23, 18.5, B)


@own
def brow(tx):
    """What is on the fur of the head: an eye patch (calico, siamese mask) and stripes."""
    o = path(f"M{4.0} {-17.2}Q{20.0} {-15.0} {21.4} {-1.0}Q{12.0} {4.0} {5.0} {-3.0}Z", H, 0)
    for sx, l in ((-5, 5.5), (0, 7.5), (5, 5.5)):
        o += path(f"M{sx + tx * 0.4} {-15.4 + abs(sx) * 0.12}l0 {l}", o=2.6, stroke=S)
    for side in (-1, 1):
        o += path(f"M{side * 20.6} {0.5}l{-side * 4.2} {0.6}M{side * 19.8} {5.5}l{-side * 4.0} {-0.4}", o=2.2, stroke=S)
    return o


@own
def muzzle(tx):
    return ell(tx, 7.5, 9.5, 7, W, 0)


@own
def nose(tx):
    return path(f"M{tx - 2.4} {4.2}h4.8l-2.4 2.8Z", N, 1.2, N)


@own
def mouth_(mouth, tx):
    o = ""
    if mouth == "smile":
        o += path(f"M{tx - 4.4} {8.2}q2.2 2.8 4.4 0q2.2 2.8 4.4 0", o=1.7)
    elif mouth == "flat":
        o += path(f"M{tx - 3.0} {10.0}h6", o=1.7)
    elif mouth == "yawn":
        o += ell(tx, 11.6, 5.4, 5.6, MOUTH, 1.8) + ell(tx, 14.4, 3.2, 2.4, TONGUE, 0)
        o += path(f"M{tx - 3.6} {8.0}l1.2 2.4l1.2 -2.4ZM{tx + 1.2} {8.0}l1.2 2.4l1.2 -2.4Z", WHITE, 0)
    elif mouth == "meow":
        o += ell(tx, 10.6, 3.6, 3.6, MOUTH, 1.7) + ell(tx, 12.3, 2, 1.4, TONGUE, 0)
    elif mouth == "blep":
        o += path(f"M{tx - 2.2} {9.0}h4.4v2.4q-2.2 3 -4.4 0Z", TONGUE, 1.2)
        o += path(f"M{tx - 4.4} {8.2}q2.2 2.8 4.4 0q2.2 2.8 4.4 0", o=1.7)
    elif mouth == "grin":
        o += path(f"M{tx - 6.4} {8.0}q6.4 11 12.8 0Z", MOUTH, 1.8) + path(
            f"M{tx - 3.0} {12.0}q3 -2 6 0q-3 3.4 -6 0Z", TONGUE, 0
        )
    elif mouth == "teeth":
        o += path(f"M{tx - 6.0} {8.4}h12q0 5.4 -6 5.4q-6 0 -6 -5.4Z", WHITE, 1.7) + path(
            f"M{tx - 3.0} {8.6}v4.4M{tx} {8.6}v5M{tx + 3.0} {8.6}v4.4", o=0.9
        )
    elif mouth == "frown":
        o += path(f"M{tx - 3.6} {11.4}q3.6 -4 7.2 0", o=1.7)
    elif mouth == "puff":  # cheeks full
        for side in (-1, 1):
            o += ell(tx + side * 8.4, 8.4, 7.4, 6, W, 0) + ell(
                tx + side * 10.5, 7.6, 3.6, 2.6, BLUSH, 0, extra=' fill-opacity="0.8"'
            )
            o += path(f"M{tx + side * 5.0} {14.6}q{side * 9} 1.6 {side * 11.4} -6.4", o=1.6)
        o += path(f"M{tx - 1.6} {9.6}q1.6 -1.4 3.2 0", o=1.7)
    elif mouth in ("pant", "pant2", "lick"):
        n = {"pant": 6.5, "pant2": 9, "lick": 6}[mouth]
        o += path(f"M{tx - 4.6} {8.2}q4.6 5.6 9.2 0Z", MOUTH, 1.7)
        o += path(f"M{tx - 2.4} {9.6}h4.8v{n - 3}q-2.4 3.4 -4.8 0Z", TONGUE, 1.3)
    return nose(tx) + g(o, dy=A.chin)


@own
def whiskers(tx):
    o = ""
    for side in (-1, 1):
        w = side * 13 + tx * 0.8
        o += path(f"M{w} {6.8}l{side * 11} -1.6M{w} {9.4}l{side * 10.5} 1.8", o=1.1)
    return o


@own
def front(flat, tx):
    """Over the face, such as ears that hang down."""
    return ""


def eye(kind, side, cx, cy, look):
    """One eye, the left (side -1) or the right (1), centered on cx, cy."""
    lx, ly = {"cross": (-side * 2.0, 1.8), "roll": (0, -2.6)}.get(kind, look)
    if kind in ("open", "wide", "half", "cross", "roll"):
        wide = kind == "wide"
        r = 1.18 if wide else 1
        o = ell(cx, cy, 4.7 * r, 5.4 * r, Y, 1.4)
        o += ell(cx + lx, cy + ly, 2.6 if wide else 3.5, 3.4 if wide else 4.3, DARK, 0)
        o += ell(cx - 1.2 + lx, cy - 2 + ly, 1.5, 1.6, WHITE, 0)
        if kind == "half":
            o += path(f"M{cx - 5.7} {cy - 1.0}A5.7 6 0 0 1 {cx + 5.7} {cy - 1.0}Z", A.lid(side), 0)
            o += path(f"M{cx - 5.2} {cy - 1.0}h10.4", o=2, stroke=A.ink)
        return o
    if kind == "closed":
        return path(f"M{cx - 4.4} {cy}q4.4 4 8.8 0", o=2.2, stroke=A.ink)
    if kind == "happy":
        return path(f"M{cx - 4.4} {cy + 2}q4.4 -5.6 8.8 0", o=2.4, stroke=A.ink)
    if kind == "squint":
        return path(f"M{cx - 3.6 * side} {cy - 3}l{side * 6} 3l{-side * 6} 3", o=2.2, stroke=A.ink)
    if kind == "dizzy":
        return path(f"M{cx - 3.4} {cy - 3.4}l6.8 6.8M{cx + 3.4} {cy - 3.4}l-6.8 6.8", o=2.3, stroke=A.ink)
    if kind == "huge":
        return ell(cx, cy, 7, 7.6, WHITE, 1.6) + ell(cx + lx, cy + ly, 1.7, 1.9, DARK, 0)
    if kind == "big":  # please?
        shine = ell(cx - 2, cy - 2.4, 2.3, 2.5, WHITE, 0) + ell(cx + 2.2, cy + 2.8, 1.2, 1.2, WHITE, 0)
        return ell(cx, cy, 6.6, 7, DARK, 1.4) + shine
    if kind == "glare":
        o = ell(cx, cy, 4.7, 5.4, Y, 1.4) + ell(cx + lx, cy + 1 + ly, 2.6, 3.2, DARK, 0)
        (ax, ay), (bx, by) = sorted(((cx - 5.8 * side, cy - 0.5), (cx + 5.6 * side, cy - 4.2)))
        o += path(f"M{ax} {ay}A5.9 6.2 0 0 1 {bx} {by}Z", A.lid(side), 0)
        return o + path(f"M{cx - 5.6 * side} {cy - 0.4}L{cx + 5.4 * side} {cy - 4.0}", o=2.4, stroke=A.ink)
    if kind == "heart":
        left = f"C{cx - 9} {cy - 1} {cx - 5} {cy - 7.5} {cx} {cy - 3.2}"
        right = f"C{cx + 5} {cy - 7.5} {cx + 9} {cy - 1} {cx} {cy + 5.4}"
        return path(f"M{cx} {cy + 5.4}{left}{right}Z", "#ff4d67", 1.4)
    raise ValueError(f"no such eyes: {kind}")


def head(x, y, rot=0, eyes="open", mouth="smile", look=(0, 0), ears=0, turn=0, s=1.0):
    """turn shifts the face towards where it looks; ears are 0 up to 1 flat; eyes one kind, or two."""
    tx = turn
    o = ears_(ears, tx) + skull() + brow(tx) + muzzle(tx)
    for side in (-1, 1):
        cheek = max(-A.face, min(A.face, side * A.blush + tx * 0.8))
        o += ell(cheek, 6.2, 3.6, 2.2, BLUSH, 0, extra=' fill-opacity="0.65"')
    ex, ey = A.eyes
    left, right = eyes if isinstance(eyes, tuple) else (eyes, eyes)
    o += eye(left, -1, -ex + tx, ey, look) + eye(right, 1, ex + tx, ey, look)
    o += mouth_(mouth, tx) + whiskers(tx) + front(ears, tx)
    return f'<g transform="translate({f(float(x))} {f(float(y))}) rotate({f(float(rot))}) scale({s})">{o}</g>'


@own
def back_marks(cx, cy, rx, ry):
    o = ell(cx - rx * 0.42, cy - ry * 0.42, rx * 0.42, ry * 0.42, H, 0)
    for i in (-9, -2, 5):
        o += path(f"M{cx + i} {cy - ry + 1.8}q-1.5 4 0.5 {ry * 0.62}", o=3, stroke=S)
    return o


@own
def side_body(cx, cy, rx=23.0, ry=13.0, rot=0):
    rx, ry = rx * A.build[0], ry * A.build[1]
    o = ell(cx, cy, rx, ry, B)
    o += ell(cx + 3, cy + ry * 0.55, rx * 0.62, ry * 0.3, W, 0)
    return g(o + back_marks(cx, cy, rx, ry), rot, cx, cy)


@own
def collar(x, y, rot=0, w=11.0):
    return g(
        path(f"M{x - w} {y}q{w} 6 {2 * w} 0", o=6.4)
        + path(f"M{x - w} {y}q{w} 6 {2 * w} 0", o=3.6, stroke=C)
        + ell(x, y + 6, 3.1, 3.1, "#ffd23f", 1.5),
        rot,
        x,
        y,
    )


def drop(x, y, s=1.0):
    return path(f"M{x} {y}q{-3.6 * s} {5.2 * s} 0 {6.4 * s}q{3.6 * s} {-1.2 * s} 0 {-6.4 * s}Z", "#8fd3ff", 1.3)


# ------------------------------------------------------------------ poses


@own
def side(cyc, stride, lift, bob, gallop=False, tired=False, pitch=0.0, **hd):
    def foot(off):
        a = TAU * (cyc + off)
        return math.cos(a) * stride, max(0.0, math.sin(a)) * lift

    off = dict(nf=0.0, ff=0.12, nr=0.5, fr=0.62) if gallop else dict(nf=0, ff=0.5, nr=0.75, fr=0.25)
    st = math.cos(TAU * cyc) if gallop else 0
    by = 69 + bob + (3 if tired else 0)
    o = ""
    wag = math.sin(TAU * cyc)
    if tired:
        o += tail(24, by + 1, (14, by + 6), (12, 86), (4, 86 + wag))
    elif gallop:
        o += tail(22, by - 3, (12, by - 10 + 3 * wag), (9, by - 4 + 5 * wag), (4, by - 13 + 6 * wag))
    else:
        o += tail(22, by - 3, (10, by - 8), (15 + 4 * wag, by - 24), (6 + 6 * wag, by - 32))
    fx, rx = 55 + 3 * st, 31 - 3 * st
    for k, hx, far in (("ff", fx + 3, 1), ("fr", rx + 4, 1), ("nf", fx, 0), ("nr", rx, 0)):
        dx, up = foot(off[k])
        o += leg(hx, by + 5, hx + dx, 91 - up, far, bend=(-3 if k[1] == "r" else 2))
    o += side_body(43, by, 23.5 + 2 * st, 13 - st, pitch)
    hy = by - 21 + (7 if tired else 0)
    o += collar(59, by - 6 + (2 if tired else 0), -14, 9)
    hd.setdefault("turn", 4)
    o += head(66, hy, **hd)
    return o


@own
def chest():
    """What is on the fur of the body, sitting."""
    o = path("M61 66q9 4 7 14q-5 6 -8 -2Z", H, 0)
    for sgn in (-1, 1):
        o += path(
            f"M{50 + sgn * 18.5} {74.0}l{-sgn * 5} {1.4}M{50 + sgn * 19.6} {81.0}l{-sgn * 5.0} {0.6}", o=2.6, stroke=S
        )
    return o + ell(50, 71, 8.6, 11, W, 0)


@own
def feet():
    return ell(33.5, 88, 7, 4.4, P) + ell(66.5, 88, 7, 4.4, P)


@own
def sit(
    tailp=0.0,
    breath=0.0,
    headx=0.0,
    heady=0.0,
    headrot=0,
    arm=None,
    armL=None,
    back="",
    held="",
    over="",
    left=False,
    **hd,
):
    """Sitting, facing us. An arm is (elbow x, y, paw x, y); `held` goes over the body, `over` over everything."""
    w = math.sin(TAU * tailp)
    m = (lambda x: 100 - x) if left else (lambda x: x)
    o = tail(m(66), 84, (m(84), 90), (m(92), 78 + 5 * w), (m(88 + 5 * w), 64 - 4 * w)) + back
    o += (
        g(
            path(f"M50 50C{70 + breath} 52 {75 + breath} 90 66 90L34 90C{25 - breath} 90 {30 - breath} 52 50 50Z", B)
            + chest(),
            cx=50,
            cy=90,
            sx=A.wide,
        )
        + feet()
    )
    late = ""
    for ax, a in ((-6, armL), (6, arm)):
        if not a:
            o += (
                path(f"M{50 + ax} {74.0}V{86.0}", o=11.5)
                + path(f"M{50 + ax} {74.0}V{86.0}", o=7, stroke=A.limb)
                + ell(50 + ax, 88, 5.6, 4, P)
            )
            continue
        d = f"M{50 + ax * 1.5} {68.0}Q{a[0]} {a[1]} {a[2]} {a[3]}"
        late += path(d, o=12) + path(d, o=7.4, stroke=A.limb) + ell(a[2], a[3], 5.2, 4.8, P)
    o += collar(50 + headx * 0.3, 57 + heady * 0.3, 0, 12)
    o += head(50 + headx, 37 + heady + breath * 0.4, headrot, **hd)
    return o + held + late + over


@own
def crouch(k, tailw=0.0, **hd):
    """k 0..1: how low; wiggling before a pounce."""
    by = 72 + 5 * k
    o = tail(24, by - 4, (12, by - 10), (14 + 7 * tailw, by - 22), (9 + 10 * tailw, by - 26))
    o += leg(32, by + 4, 29, 91, 1, -5) + leg(60, by + 5, 68, 91, 1, 2)
    o += side_body(42, by - 1 + 2 * tailw * 0.5, 23, 13, 7 * k)
    o += leg(28, by + 5, 24, 91, 0, -6) + leg(56, by + 6, 63, 91, 0, 2)
    o += collar(60, by - 4 + 3 * k, -14, 9)
    hd.setdefault("turn", 4)
    return o + head(67, by - 18 + 5 * k, **hd)


@own
def air(k):
    """k 0 take-off, 1 apex, 2 coming down with paws out."""
    rot = (-24, -2, 22)[k]
    o = tail(22, 62, (10, 62), (8, 74), (2, 80)) if k == 0 else tail(22, 60, (10, 56), (10, 44), (4, 36))
    legs = {
        0: ((60, 68, 74, 66), (30, 70, 17, 86)),
        1: ((60, 70, 74, 76), (30, 70, 18, 78)),
        2: ((60, 70, 76, 80), (30, 68, 15, 72)),
    }[k]
    for hx, hy, px, py in legs:
        o += leg(hx + 3, hy - 1, px + 3, py - 2, 1)
    o += side_body(43, 62, 25, 12)
    for hx, hy, px, py in legs:
        o += leg(hx, hy, px, py)
    o += collar(60, 56, -14, 9) + head(
        67, 41, eyes=("open", "happy", "wide")[k], mouth="meow" if k else "smile", turn=4, ears=(0.4, 0, 0)[k]
    )
    return g(o, rot, 48, 58, dx=-A.broad if k == 2 else 0, dy=-A.hang if k == 0 else 0)


@own
def rump(b):
    """What is on the fur of the body, lying down."""
    return path("M27 70q10 -8 20 -5q-2 10 -14 11Z", H, 0) + "".join(
        path(f"M{i} {67 - b}q-3 5 -1 10", o=3, stroke=S) for i in (30, 38)
    )


@own
def loaf(breath, eyes="closed", z=None, **hd):
    o = tail(24, 84, (12, 90), (18, 93), (34, 91))
    b = breath
    o += path(
        f"M20 88C{16 - b} {66 - b} 34 {60 - b} 50 {62 - b}C{70 + b} {62 - b} {80 + b} 74 76 88Q74 91 70 91H26Q21 91 20 88Z",
        B,
    )
    o += rump(b)
    o += ell(60, 88, 6, 3.6, P)
    o += head(62, 68 - b * 0.5, 4, eyes=eyes, turn=2, ears=0.25, **hd)
    if z is not None:
        for i in range(2):
            t = (z + i * 0.5) % 1
            x, y, s = 82 + 7 * t + 2 * math.sin(6 * t), 50 - 34 * t, 3.2 + 3.6 * t
            zz = f"M{x} {y}h{s}l{-s} {s}h{s}"
            o += path(zz, o=4.4, stroke=WHITE) + path(zz, o=2, stroke="#5b6ea8")
    return o


@own
def upside(k, **hd):
    """Rolling on its back, paws in the air."""
    w = math.sin(TAU * k)
    o = tail(22, 82, (12, 84), (8, 92), (2, 84 - 6 * w))
    o += ell(43, 78, 24, 12.5, B) + ell(43, 73.5, 17, 6.5, W, 0)
    for x, ph in ((30, 0), (38, 1), (50, 0.5), (57, 1.5)):
        a = math.sin(TAU * k + ph * math.pi)
        px, py = x + 5 * a, 55 + 2.5 * abs(a)
        d = f"M{x} 72Q{x + 1} 62 {px} {py}"
        o += (
            path(d, o=12) + path(d, o=7.4, stroke=A.limb) + ell(px, py, 5.2, 4.6, P) + ell(px, py - 0.4, 2.2, 1.7, E, 0)
        )
    o += head(73, 73, 150 + 8 * w, **{"ears": A.upended, **hd})
    return g(o, dx=-3, dy=-5, cx=43, cy=92, sx=0.94, sy=0.94)


@own
def stretch(k, **hd):
    """Play bow: chest down, bottom up. k 0..1."""
    o = tail(20, 66 - 8 * k, (10, 50), (16, 36), (8, 30))
    o += leg(27, 70 - 6 * k, 25, 91, 1, -3)
    o += leg(60, 80, 76 + 8 * k, 91, 1, 0)
    o += side_body(41, 71 - 1 * k, 24, 12, 17 * k)
    o += leg(24, 70 - 6 * k, 21, 91, 0, -3)
    o += leg(56, 82, 73 + 9 * k, 91, 0, 0)
    o += head(66 + 3 * k, 56 + 13 * k, 6 * k, turn=4, **hd)
    return o


def mug(x, y, rot=0):
    m = path(f"M{x + 5} {y - 9}q7 0 5 5q-2 4 -6 3", o=5.4) + path(
        f"M{x + 5} {y - 9}q7 0 5 5q-2 4 -6 3", o=2.2, stroke="#e8f1ff"
    )
    m += path(f"M{x - 6} {y - 12}h12v10q0 2 -2 2h-8q-2 0 -2 -2Z", "#e8f1ff", 2.4)
    m += path(f"M{x - 2.6} {y - 6.6}q0 -2.6 2.6 -1q2.6 -1.6 2.6 1q0 2 -2.6 3.4q-2.6 -1.4 -2.6 -3.4Z", "#ff5d73", 0)
    return g(m, rot, x, y - 6)


def box(front=True):
    if not front:
        return path("M20 66h60v8h-60Z", "#a9753f", 2.6)
    b = (
        path("M18 68h64l-4 23h-56Z", "#d9a566", 2.8)
        + path("M18 68l-9 -6M82 68l9 -6", o=6.5)
        + path("M18 68l-9 -6M82 68l9 -6", o=3, stroke="#c08a4c")
    )
    return (
        b
        + path("M44 68h12v8l-3 -2l-3 2l-3 -2l-3 2Z", "#f0d3a2", 0)
        + path("M62 84v-5m-2 1.6l2 -2l2 2M69 84v-5m-2 1.6l2 -2l2 2", o=1.4, stroke="#8a5c2c")
    )
