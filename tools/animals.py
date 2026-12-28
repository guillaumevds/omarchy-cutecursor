"""The animals. Each is the cat of body.py, except where it says otherwise.

A method named after a function in body.py takes its place; `muzzle.usual` and the
like are the cat's own. Colors are placeholders, see Coats.js: B body, W belly,
P paw, S stripe, H patch, E ear, N nose, Y eye, C collar, T tip of the tail.
"""

from itertools import pairwise

from body import *

SHELL, LEAF, SHINE = "#fff6e4", "#6fbf5a", ' fill-opacity="0.75"'


def bend(p, a, b):
    """The stretch from a to b (0..1) of a curve given by its four points."""

    def cut(p, t):
        rows = [p]
        while len(rows[-1]) > 1:
            rows.append([((1 - t) * x + t * u, (1 - t) * y + t * v) for (x, y), (u, v) in pairwise(rows[-1])])
        return [r[0] for r in rows], [r[-1] for r in reversed(rows)]

    p = cut(p, a)[1] if a else p
    p = cut(p, (b - a) / (1 - a))[0] if b < 1 else p
    return "M{:.1f} {:.1f}C{:.1f} {:.1f} {:.1f} {:.1f} {:.1f} {:.1f}".format(*(v for q in p for v in q))


def along(x, y, c1, c2, end, t):
    """The point at t (0..1) of a curve that starts at x, y."""
    return tuple(
        (1 - t) ** 3 * a + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * c + t**3 * d
        for a, b, c, d in zip((x, y), c1, c2, end, strict=True)
    )


def turned(x, y, deg, cx, cy):
    """Where x, y goes when all is turned around cx, cy."""
    a = math.radians(deg)
    return cx + (x - cx) * math.cos(a) - (y - cy) * math.sin(a), cy + (x - cx) * math.sin(a) + (y - cy) * math.cos(a)


def spots(*at, fill=S):
    """Each is x, y, how wide, how high, and turned by how much."""
    return "".join(ell(x, y, rx, ry, fill, 0, rot) for x, y, rx, ry, rot in at)


class Cat:
    """What the parts and poses in body.py ask of an animal."""

    limb = B  # color of its arms and legs
    hand = P  # and of what is at the end of its arms
    ink = L  # of an eye that is shut
    eyes = 9.2, -0.5  # how far apart, how high
    blush = 15  # how far apart its cheeks, and how far they may go
    face = 19.5
    chin = 0  # how much lower its mouth is
    build = 1, 1  # length and height, on all fours
    wide = 1  # sitting
    upended = 0  # where its ears go, standing on its head
    broad = 0  # how much of its head would stick out, on a jump
    hang = 5  # and of its tail
    food = lump = None

    def lid(self, side):
        return B if side < 0 else H


class Plain(Cat):
    """No stripes, no whiskers, and a button of a nose."""

    snout = 9.5, 7

    def lid(self, side):
        return B

    def brow(self, tx):
        return ""

    def muzzle(self, tx):
        return ell(tx, 7.5, *self.snout, W, 0)

    def nose(self, tx):
        return ell(tx, 4.8, 3.2, 2.4, N, 1) + ell(tx - 0.9, 4.1, 1, 0.6, WHITE, 0, extra=SHINE)

    def whiskers(self, tx):
        return ""

    def back_marks(self, cx, cy, rx, ry):
        return ""

    def rump(self, b):
        return ""

    def chest(self):
        return ell(50, 72, 10.5, 12, W, 0)


class Stub:
    """A tail that is hardly there."""

    puff, hang = (5, 5, W), 0

    def tail(self, x, y, c1, c2, end, w=6.5):
        px, py = along(x, y, c1, c2, end, 0.12)
        rx, ry, fill = self.puff
        return ell(px, py, rx, ry, fill)


class Bushy:
    """A thick brush of a tail, maybe with rings."""

    brush, white, rings = 11, 0.66, ()

    def tail(self, x, y, c1, c2, end, w=6.5):
        p = [(x, y), *inside((c1, c2, end), self.brush / 2 + 3)]
        o = tube(bend(p, 0, 1), 7, B) + tube(bend(p, 0.3, 1), self.brush, B) + path(bend(p, 0, 0.5), o=7, stroke=B)
        for a, b in self.rings:
            o += path(bend(p, a, b), o=self.brush, stroke=S, cap="butt")
        return o + path(bend(p, self.white, 1), o=self.brush, stroke=T)


class Hopper:
    """Gets about by hopping."""

    ear = 0.3

    def side(self, cyc, stride, lift, bob, gallop=False, tired=False, pitch=0.0, **hd):
        a = TAU * cyc
        up, going = max(0.0, math.sin(a)), math.cos(a)
        h = up * (11 if gallop else 3 if tired else 8)
        by = 71 - h + (1.5 if not up else 0) + (3 if tired else 0)
        reach = (13 if gallop else 9) * (up**0.5)
        o = tail(22, by - 3, (12, by - 6), (8, by - 10), (4, by - 14))
        hind = 26 - reach * (1.2 if going > 0 else 0.1), min(91, 91 - h * (0.35 if going > 0 else 1.05))
        fore = 60 + reach * (0.5 if going > 0 else 1.2), min(91, 91 - h * (1.1 if going > 0 else 0.45))
        tilt = -going * up * (16 if gallop else 11)
        o += leg(33, by + 4, hind[0] + 5, hind[1], True, -6) + leg(57, by + 5, fore[0] + 4, fore[1], True, 2)
        o += side_body(43, by, 23, 13, tilt)
        o += leg(29, by + 5, hind[0], hind[1], False, -7) + leg(53, by + 6, fore[0], fore[1], False, 2)
        o += self.thigh(30, by + 4, tilt)
        hy = by - 20 + tilt * 0.45 + (6 if tired else 0)
        hd["ears"] = max(hd.get("ears", 0), 0.25 + self.ear * (up if going < 0 else 1.5 * up))
        hd.setdefault("turn", 4)
        return o + collar(59, by - 6 + tilt * 0.3, -14, 9) + head(66, hy, **hd)

    def thigh(self, x, y, tilt):
        return ell(x, y, 9.5, 8.5, B, 0) + path(f"M{x - 8} {y - 4}Q{x + 2} {y - 12} {x + 9} {y + 1}", o=2)


# ------------------------------------------------------------------ on four legs


class Dog(Plain):
    chin, snout, blush = 1.6, (10.5, 8), 14
    face = 16.5

    def lid(self, side):
        return B if side < 0 else S

    def skull(self):
        return ell(0, 0, 21, 18.5, B)

    def ears_(self, flat, tx):
        return ""

    def brow(self, tx):
        return ell(10.4 + tx * 0.7, -2, 8.2, 9.4, S, 0, 12)

    def front(self, flat, tx):  # they flap when it runs
        o = ""
        for s in (-1, 1):
            x, y = s * (25 + 5 * flat), 7 - 15 * flat
            o += path(
                f"M{s * 10} -16.5Q{s * 23} {-21 - 2 * flat} {s * (27 + 4 * flat)} {-6 - 9 * flat}Q{x + s * 4} {y + 5} {x - s * 5} {y + 3}Q{s * 17} {-1 - 5 * flat} {s * 10} -16.5Z",
                H,
            )
        return o

    def nose(self, tx):
        return ell(tx, 4.4, 4, 3, N, 1) + ell(tx - 1.2, 3.5, 1.3, 0.8, WHITE, 0, extra=SHINE)

    def back_marks(self, cx, cy, rx, ry):
        return spots(
            (cx - rx * 0.45, cy - ry * 0.4, 6.5, 4.4, -8),
            (cx + 3, cy - ry * 0.55, 4, 2.8, 10),
            (cx - 2, cy + 3, 2.6, 2, 0),
        )

    def rump(self, b):
        return spots((36, 70 - b, 7, 4.4, -14), (29, 82, 3, 2.4, 0))

    def chest(self):
        return spots((64, 68, 4.4, 5.4, 20), (34.5, 78, 3, 3.8, -10)) + ell(50, 71, 9.5, 12, W, 0)

    def tail(self, x, y, c1, c2, end, w=6.5):
        p = [(x, y), c1, c2, end]
        return tube(bend(p, 0, 0.8), 6.5, B) + path(bend(p, 0.62, 0.8), o=6.5, stroke=T)

    def food(self, left):
        x = 3 if left else 8
        knobs = "".join(ell(s * x, t * 2.8, 3.4, 3.2, SHELL, 1.8) for s in (-1, 1) for t in (-1, 1))
        return (
            knobs
            + path(f"M{-x} -2.4H{x}V2.4H{-x}Z", SHELL, 1.8)
            + path(f"M{-x} -1.6H{x}V1.6H{-x}Z", SHELL, 0)
            + "".join(ell(s * x, t * 2.4, 2.4, 2.2, SHELL, 0) for s in (-1, 1) for t in (-1, 1))
        )


class Panda(Stub, Plain):
    limb, ink, snout, chin = H, W, (8.4, 6.6), 0.6
    build, wide, eyes = (1.02, 1.14), 1.06, (9.6, 0)

    def lid(self, side):
        return H

    def skull(self):
        return ell(0, 0, 23.5, 19, B)

    def ears_(self, flat, tx):
        return "".join(ell(s * (17 + 1.5 * flat), -14.5 + 4 * flat, 7.6, 7.6, H) for s in (-1, 1))

    def brow(self, tx):
        return "".join(ell(s * 10.4 + tx, 1, 7.4, 8.8, H, 0, s * 24) for s in (-1, 1))

    def nose(self, tx):
        return ell(tx, 4.8, 3.2, 2.2, N, 0) + ell(tx - 0.9, 4.2, 1, 0.6, WHITE, 0, extra=SHINE)

    def back_marks(self, cx, cy, rx, ry):
        a, b = 0.26, 0.7
        ya, yb = ry * math.sqrt(1 - a * a) - 1, ry * math.sqrt(1 - b * b) - 1
        return path(
            f"M{cx + a * rx} {cy - ya}Q{cx + 0.5 * rx} {cy - ya} {cx + b * rx} {cy - yb}V{cy + yb}Q{cx + 0.5 * rx} {cy + ya} {cx + a * rx} {cy + ya}Q{cx + 0.12 * rx} {cy + 0.0} {cx + a * rx} {cy - ya}Z",
            H,
            0,
        )

    def rump(self, b):
        return path(f"M45 {63.6 - b}Q56 {60 - b} 66 {67 - b}L73 89.4H52Q46 76 45 {63.6 - b}Z", H, 0)

    def chest(self):
        return path("M50 51.5C61 52 65 60 67 68Q50 74 33 68C35 60 39 52 50 51.5Z", H, 0) + ell(50, 79, 10, 8, W, 0)

    def food(self, left):
        if left:
            return path("M-5 0H3", o=7) + path("M-5 0H3", o=3.6, stroke=LEAF) + path("M-1 -2v4", o=1.2)
        return (
            path("M-13 0H10", o=8)
            + path("M-13 0H10", o=4.4, stroke=LEAF)
            + path("M-6 -2.4v4.8M2 -2.4v4.8", o=1.3)
            + path("M-6 -2Q-6 -9 1 -11Q1 -4 -6 -2ZM2 2Q3 9 10 10Q9 3 2 2Z", "#8fdc72", 1.5)
        )


class Frog(Hopper, Plain):
    eyes, chin, build = (10.6, -11.4), 0.4, (1, 0.96)

    def skull(self):
        return ell(0, 3, 25, 15.5, B)

    def ears_(self, flat, tx):
        return "".join(ell(s * 10.6 + tx, -11 + 1.5 * flat, 8.8, 8.8, B) for s in (-1, 1))

    def brow(self, tx):
        return "".join(ell(s * 10.6 + tx, -10, 7.4, 7.6, B, 0) for s in (-1, 1)) + spots(
            (-15, -3, 2.6, 1.7, -20), (16, -2.4, 2.2, 1.5, 20), (-10.6, 0.4, 1.4, 1, 0)
        )

    def muzzle(self, tx):
        return path(f"M-20.5 9Q{tx} 13 20.5 9Q15 17.2 0 17.2Q-15 17.2 -20.5 9Z", W, 0)

    def nose(self, tx):
        return ell(tx - 2, 0.6, 0.9, 0.7, L, 0) + ell(tx + 2, 0.6, 0.9, 0.7, L, 0)

    def tail(self, *a):
        return ""

    def back_marks(self, cx, cy, rx, ry):
        return spots(
            (cx - rx * 0.4, cy - ry * 0.5, 5, 3, -14),
            (cx + 1, cy - ry * 0.62, 3.4, 2.2, 0),
            (cx - 2, cy - 1, 2.6, 1.8, 0),
        )

    def rump(self, b):
        return spots((34, 69 - b, 5, 3, -16), (44, 67 - b, 3, 2, 0), (28, 78, 2.6, 2, 0))

    def chest(self):
        return ell(50, 70, 12, 14, W, 0) + "".join(
            ell(50 + s * 18, 81, 10, 9.5, B) + spots((50 + s * 19, 77, 2.8, 1.8, s * 20)) for s in (-1, 1)
        )

    def feet(self):
        return "".join(
            ell(50 + s * 20, 89, 9.5, 3.4, P) + path(f"M{50 + s * 17} 87.6v2.6M{50 + s * 22} 87.6v2.6", o=1.1)
            for s in (-1, 1)
        )

    def mouth_(self, mouth, tx):
        lip = {
            "smile": "M{} 7.6q12.5 8.4 25 0",
            "flat": "M{} 9.6q12.5 1.6 25 0",
            "frown": "M{} 12q12.5 -5.4 25 0",
            "blep": "M{} 7.6q12.5 8.4 25 0",
        }.get(mouth)
        if mouth == "lick":
            return (
                self.nose(tx)
                + path(f"M{tx - 12.5} 7.6q12.5 8.4 25 0", o=1.8)
                + path(f"M{tx} 12Q{tx + 6} 20 {tx + 13} 13Q{tx + 17} 5 {tx + 12} 2", o=6)
                + path(f"M{tx} 12Q{tx + 6} 20 {tx + 13} 13Q{tx + 17} 5 {tx + 12} 2", o=3.4, stroke=TONGUE)
            )
        if not lip:
            return self.nose(tx) + g(
                mouth_.usual(mouth, tx).replace(self.nose(tx), "", 1), cx=tx, cy=9, sx=1.35, sy=1.05
            )
        return (
            self.nose(tx)
            + (path(f"M{tx - 2.6} 11.4h5.2v3q-2.6 3.4 -5.2 0Z", TONGUE, 1.3) if mouth == "blep" else "")
            + path(lip.format(f(tx - 12.5)), o=1.8)
        )

    def food(self, left):
        wings = ell(-3, -5, 6, 3.4, WHITE, 1.4, 24, ' fill-opacity="0.9"') + ell(
            -3, 5, 6, 3.4, WHITE, 1.4, -24, ' fill-opacity="0.9"'
        )
        return (
            wings
            if left
            else wings
            + ell(0, 0, 8, 4.4, "#4a4a66", 1.8)
            + ell(8, 0, 3.6, 3.6, "#4a4a66", 1.6)
            + ell(9.4, -1.6, 1.5, 1.5, "#ff6b5e", 0)
            + ell(9.4, 1.6, 1.5, 1.5, "#ff6b5e", 0)
        )

    lump = (
        ell(92, 88, 4, 3, "#4a4a66", 1.6)
        + ell(89, 84.6, 3.2, 1.8, WHITE, 1, 40)
        + ell(95, 84.6, 3.2, 1.8, WHITE, 1, -40)
        + ell(95, 88, 1, 1, "#ff6b5e", 0)
    )


class Rabbit(Hopper, Stub, Plain):
    puff, eyes, ear, blush = (5.6, 5.4, W), (8.8, -0.5), 0.5, 13.6
    upended = 1.2

    def skull(self):
        return ell(0, 0, 20.5, 18, B)

    def ears_(self, flat, tx):
        o = ""
        for s in (-1, 1):
            r = s * (9 + 62 * flat) + (7 if s > 0 else 0)
            o += g(ell(s * 7.5, -24, 5.6, 12.8, B) + ell(s * 7.5, -24, 2.6, 9, E, 0), r, s * 7.5, -13)
        return o

    def muzzle(self, tx):
        return "".join(ell(tx + s * 4.2, 8.6, 5.8, 5, W, 0) for s in (-1, 1))

    def nose(self, tx):
        return path(f"M{tx - 2.4} {4.4}h4.8l-2.4 2.6Z", N, 1.4, N)

    def mouth_(self, mouth, tx):
        teeth = (
            path(f"M{tx - 2.2} 9.4h4.4v4q-2.2 .8 -4.4 0Z", WHITE, 1.1) + path(f"M{tx} 10v3.4", o=0.8)
            if mouth in ("smile", "flat")
            else ""
        )
        return teeth + mouth_.usual(mouth, tx)

    def whiskers(self, tx):
        return whiskers.usual(tx)

    def thigh(self, x, y, tilt):
        return ell(x, y, 10.5, 9.5, B, 0) + path(f"M{x - 9} {y - 4}Q{x + 2} {y - 14} {x + 10} {y + 1}", o=2)

    def food(self, left):
        green = path("M-9 0Q-14 -7 -18 -6M-9 0Q-15 0 -19 0M-9 0Q-14 7 -18 6", o=4.6) + path(
            "M-9 0Q-14 -7 -18 -6M-9 0Q-15 0 -19 0M-9 0Q-14 7 -18 6", o=2.2, stroke=LEAF
        )
        if left:
            return g(green + path("M-10 -3.6Q-5 -5 -5 0Q-5 5 -10 3.6Z", "#ff8a3c", 1.8), dx=10)
        return g(
            green
            + path("M-10 -4.6Q2 -6.4 14 0Q2 6.4 -10 4.6Q-12 0 -10 -4.6Z", "#ff8a3c", 2)
            + path("M-5 -4.6v3M1 4v-3M5 -3v2", o=1.1),
            dx=3,
        )


class Fox(Bushy, Plain):
    brush, white, eyes = 12, 0.7, (9.4, -1.5)

    def ears_(self, flat, tx):
        o = ""
        for s in (-1, 1):
            x, y = s * (18 + 6 * flat), -31 + 15 * flat
            o += path(f"M{s * 3} -13Q{x - s * 6} {y + 4} {x} {y}Q{x + s * 5} {y + 10} {s * 22} -4Z", B)
            o += path(
                f"M{x - s * 5} {y + 7}Q{x - s * 2} {y + 1} {x} {y}Q{x + s * 2} {y + 4} {x + s * 2.6} {y + 9}Z", S, 0
            ) + path(f"M{s * 9} -13L{x - s * 0.4} {y + 9}L{s * 18.4} -8Z", E, 1.6, E)
            o += path(f"M{s * 3} -13Q{x - s * 6} {y + 4} {x} {y}Q{x + s * 5} {y + 10} {s * 22} -4", o=OL)
        return o

    def skull(self):
        return path(
            "M0 -17C13 -17 21.5 -11 23.5 -2L29 5.6Q22 8.4 15 12.8Q7 18.6 0 18.6Q-7 18.6 -15 12.8Q-22 8.4 -29 5.6L-23.5 -2C-21.5 -11 -13 -17 0 -17Z",
            B,
        )

    def muzzle(self, tx):
        return path(
            f"M-26 5.8Q-17 1 {tx - 8} 5.4Q{tx - 3} 7 {tx} 1.6Q{tx + 3} 7 {tx + 8} 5.4Q17 1 26 5.8Q20 8 14 11.8Q6 17 0 17Q-6 17 -14 11.8Q-20 8 -26 5.8Z",
            W,
            0,
        )

    def nose(self, tx):
        return ell(tx, 5.2, 3.4, 2.5, N, 1) + ell(tx - 1, 4.5, 1, 0.6, WHITE, 0, extra=SHINE)

    def chest(self):
        return path("M50 51.5C60 52 60 62 57 68Q54 72 50 78Q46 72 43 68C40 62 40 52 50 51.5Z", W, 0)

    def food(self, left):
        bone = (
            path("M-2 0H-12", o=5.6)
            + ell(-13, -2, 2.6, 2.5, SHELL, 1.6)
            + ell(-13, 2, 2.6, 2.5, SHELL, 1.6)
            + path("M-2 0H-12", o=2.6, stroke=SHELL)
        )
        if left:
            return g(bone + ell(1, -2, 2.8, 2.6, SHELL, 1.6) + ell(1, 2, 2.8, 2.6, SHELL, 1.6), dx=6)
        return (
            bone
            + path("M-4 -3Q0 -9 7 -7.4Q13 -5 12 1Q10 8 3 6.4Q-3 5 -4 3Z", "#b5652f", 2)
            + path("M3 -4.4q4 -1 6 2", o=1.6, stroke="#e59a5c")
        )


class Raccoon(Bushy, Plain):
    brush, white, rings, ink = 11, 0.86, ((0.34, 0.46), (0.6, 0.72)), W
    snout, build, wide = (9, 6.8), (1, 1.08), 1.04

    def lid(self, side):
        return H

    def ears_(self, flat, tx):
        return "".join(
            path(
                f"M{s * 6} -13Q{s * (12 + 3 * flat)} {-28 + 8 * flat} {s * (20 + 3 * flat)} {-23 + 8 * flat}Q{s * (25 + 2 * flat)} {-15 + 5 * flat} {s * 21} -5Z",
                B,
            )
            + path(
                f"M{s * 11} -13Q{s * (14 + 3 * flat)} {-23 + 8 * flat} {s * (19 + 3 * flat)} {-19 + 8 * flat}Q{s * (21 + 2 * flat)} {-14 + 5 * flat} {s * 18.6} -8Z",
                E,
                0,
            )
            for s in (-1, 1)
        )

    def skull(self):
        return path(
            "M0 -17.6C13 -17.6 21.5 -11 23.5 -2L27.5 5Q22 8.6 16 12.8Q8 18.6 0 18.6Q-8 18.6 -16 12.8Q-22 8.6 -27.5 5L-23.5 -2C-21.5 -11 -13 -17.6 0 -17.6Z",
            B,
        )

    def brow(self, tx):
        o = path(f"M-23.6 -3Q-14 -14 {tx} -7Q14 -14 23.6 -3L26 5Q14 12 0 11Q-14 12 -26 5Z", W, 0)
        o += path(
            f"M-25.4 4.6Q-23 -5 -11 -7.4Q-3 -7 {tx} -3Q3 -7 11 -7.4Q23 -5 25.4 4.6Q14 8.8 {tx + 6} 4.6Q{tx} 2 {tx - 6} 4.6Q-14 8.8 -25.4 4.6Z",
            H,
            0,
        )
        return o + path(
            f"M{tx * 0.4 - 2.4} -16Q{tx * 0.7 - 1.6} -8 {tx - 2} 2H{tx + 2}Q{tx * 0.7 + 1.6} -8 {tx * 0.4 + 2.4} -16Z",
            S,
            0,
        )

    def food(self, left):
        crust = path("M-11 -7.4Q-14.6 0 -11 7.4", o=7) + path("M-11 -7.4Q-14.6 0 -11 7.4", o=4, stroke="#d9964a")
        if left:
            return g(crust, dx=11)
        return (
            path("M-11 -7Q-13 0 -11 7L13 0Z", "#ffd25e", 2)
            + spots((-6, -2, 2.4, 2.2, 0), (-5, 3.6, 2, 1.8, 0), (2, 0.2, 2.2, 1.9, 0), fill="#e2503f")
            + crust
        )


class Pig(Plain):
    chin, build, wide = 5.2, (1.03, 1.14), 1.06

    def skull(self):
        return ell(0, 0, 22.5, 19, B)

    def ears_(self, flat, tx):
        return ""

    def front(self, flat, tx):  # folded over at the tip
        return "".join(
            path(
                f"M{s * 6} -17Q{s * 12} {-27 + 5 * flat} {s * (23 + 2 * flat)} {-22 + 9 * flat}Q{s * 24} {-12 + 6 * flat} {s * (19 + flat)} {-8 + 3 * flat}Q{s * 13} -9 {s * 6} -17Z",
                H,
            )
            + path(
                f"M{s * 11} -17Q{s * 16} {-21 + 5 * flat} {s * 20} {-18 + 7 * flat}Q{s * 20} -13 {s * 18} -11Q{s * 14} -12 {s * 11} -17Z",
                E,
                0,
            )
            for s in (-1, 1)
        )

    def brow(self, tx):
        return spots((-13, -8, 5, 3.6, -20), (14.5, 1, 4.4, 3.4, 20))

    def muzzle(self, tx):
        return ""

    def nose(self, tx):
        return ell(tx, 6.4, 8.4, 6, W, 2) + ell(tx - 2.8, 6.4, 1.5, 2.3, N, 0) + ell(tx + 2.8, 6.4, 1.5, 2.3, N, 0)

    def back_marks(self, cx, cy, rx, ry):
        return spots((cx - rx * 0.4, cy - ry * 0.3, 7, 4.6, -10), (cx + 5, cy - ry * 0.5, 4.4, 3, 10))

    def rump(self, b):
        return spots((35, 72 - b, 7, 4.6, -10))

    def chest(self):
        return spots((63, 70, 5, 6, 14), (36, 80, 4, 4.6, 0)) + ell(50, 72, 10, 12, W, 0)

    def tail(self, x, y, c1, c2, end, w=6.5):
        px, py = along(x, y, c1, c2, end, 0.25)
        s = 1 if c1[0] > x else -1
        d = f"M{px - s * 3} {py}q{s * 5} 3 {s * 7} -1.6q{s * 1} -5 {-s * 3} -4.6q{-s * 3.4} 1.6 0 4.4q{s * 4} 2 {s * 8} -3"
        return tube(d, 2.6, H)

    def food(self, left):
        stalk = path("M0 -6Q1 -10 4 -11", o=2.2) + path("M1.4 -8Q6 -13 11 -10Q7 -6 1.4 -8Z", LEAF, 1.3)
        if left:
            return (
                path("M-5 -6Q0 -4 5 -6Q1 0 5 7Q0 5 -5 7Q-1 0 -5 -6Z", SHELL, 1.8) + ell(0, 0.4, 0.9, 1.5, L, 0) + stalk
            )
        return (
            path("M0 -6Q9 -11 10 -1Q9 9 3 9Q0 7.6 -3 9Q-9 9 -10 -1Q-9 -11 0 -6Z", "#ff5d5d", 2)
            + ell(-5, -2.4, 1.7, 2.6, WHITE, 0, 24, SHINE)
            + stalk
        )


class Koala(Plain):
    eyes, chin, snout, build, wide, broad = (10.4, -1.6), 4, (8, 5), (0.98, 1.14), 1.05, 7

    def skull(self):
        return ell(0, 0, 21.5, 18.6, B)

    def ears_(self, flat, tx):
        return "".join(
            ell(s * (21 + flat), -11 + 6 * flat, 11, 10.6, B)
            + ell(s * (21.6 + flat), -10 + 6 * flat, 7, 6.8, E, 0)
            + path(
                f"M{s * (28 + flat)} {-7 + 6 * flat}l{-s * 5} -1.6M{s * (27 + flat)} {-13 + 6 * flat}l{-s * 4.6} .8",
                o=1.6,
                stroke=W,
            )
            for s in (-1, 1)
        )

    def muzzle(self, tx):
        return ell(tx, 12, 8.4, 5, W, 0)

    def nose(self, tx):
        return ell(tx, 3.6, 4.7, 6.6, N, 1) + ell(tx - 1.5, 0.4, 1.2, 1.9, WHITE, 0, 12, SHINE)

    def tail(self, *a):
        return ""

    def food(self, left):
        twig = path("M-13 1Q0 -2 11 1", o=4.2) + path("M-13 1Q0 -2 11 1", o=1.8, stroke="#a9753f")
        if left:
            return twig
        return twig + "".join(
            path(f"M{x} 0Q{x + 1} {s * 8} {x + 10} {s * 9}Q{x + 9} {s * 2} {x} 0Z", "#7fc4a0", 1.5)
            for x, s in ((-10, -1), (-5, 1), (1, -1), (4, 1))
        )


class Monkey(Plain):
    eyes, chin, wide, blush = (8, -1.5), 0.8, 0.96, 13

    def lid(self, side):
        return W

    def skull(self):
        return path("M-3 -18Q-2 -24 3 -24M2 -18Q3 -22 7 -22", o=3.4) + ell(0, 0, 20.5, 18.5, B)

    def ears_(self, flat, tx):
        return "".join(ell(s * 22.5, 0, 8, 8.4, B) + ell(s * 23, 0, 4.8, 5.2, E, 0) for s in (-1, 1))

    def muzzle(self, tx):
        return "".join(ell(s * 7 + tx, -2, 8.8, 9.6, W, 0) for s in (-1, 1)) + ell(
            tx, 8.6, 14 - abs(tx) * 0.4, 8.4, W, 0
        )

    def nose(self, tx):
        return ell(tx - 1.5, 4.6, 1.1, 0.8, N, 0) + ell(tx + 1.5, 4.6, 1.1, 0.8, N, 0)

    def tail(self, x, y, c1, c2, end, w=6.5):
        s = 1 if c1[0] > x else -1
        d = (
            bend([(x, y), *inside((c1, c2, end), 9)], 0, 1)
            + f"q{-s * 1} -7 {-s * 7} -5q-{4 if s > 0 else -4} 4 {s * 1} 6"
        )
        return tube(d, 4.6, B)

    def food(self, left):
        if left:
            return g(
                "".join(
                    path(d, "#ffd84a", 1.7)
                    for d in (
                        "M0 -4Q-8 -2 -10 7Q-4 6 0 0Z",
                        "M0 -4Q8 -2 10 7Q4 6 0 0Z",
                        "M-2.6 -5Q-3.6 4 0 10Q3.6 4 2.6 -5Z",
                    )
                )
                + path("M0 -5v-4", o=3.4),
                -90,
            )
        return (
            path("M-12 -5Q-8 8 6 6Q12 4 13 -1Q4 2 -3 -2Q-8 -5 -9 -7Z", "#ffd84a", 2)
            + path("M-11.4 -5.6l1.6 -1.6M13 -1l.1 .6", o=3)
            + path("M-7 0Q-2 5 7 3.4", o=1, stroke="#d9a92c")
        )


class Hamster(Stub, Plain):
    puff, eyes, build, wide = (3.4, 3, B), (9.6, -1.5), (0.96, 1.16), 1.08

    def skull(self):
        return path(
            "M0 -17.5C12 -17.5 21 -11 23.4 -1C28 7 23 17 13 17.6Q6 19 0 18.6Q-6 19 -13 17.6C-23 17 -28 7 -23.4 -1C-21 -11 -12 -17.5 0 -17.5Z",
            B,
        )

    def ears_(self, flat, tx):
        return "".join(
            ell(s * (15.5 + 2 * flat), -14.5 + 5 * flat, 6.6, 6.6, H)
            + ell(s * (15.5 + 2 * flat), -13.6 + 5 * flat, 3.6, 3.6, E, 0)
            for s in (-1, 1)
        )

    def brow(self, tx):
        return path(f"M{tx * 0.4 - 4} -16.4Q{tx * 0.7} -4 {tx * 0.4 + 4} -16.4Z", S, 0)

    def muzzle(self, tx):
        return "".join(ell(s * 13.6 + tx * 0.5, 9.4, 9, 6.8, W, 0) for s in (-1, 1)) + ell(tx, 9.4, 7.4, 6, W, 0)

    def nose(self, tx):
        return ell(tx, 4.8, 2.2, 1.7, N, 0)

    def mouth_(self, mouth, tx):
        return Rabbit.mouth_(self, mouth, tx)

    def whiskers(self, tx):
        return whiskers.usual(tx)

    def back_marks(self, cx, cy, rx, ry):
        return path(
            f"M{cx - rx * 0.8} {cy - ry * 0.5}Q{cx} {cy - ry * 1.3} {cx + rx * 0.7} {cy - ry * 0.6}Q{cx} {cy - ry * 0.82} {cx - rx * 0.8} {cy - ry * 0.5}Z",
            S,
            0,
        )

    def chest(self):
        return ell(50, 73, 12, 13, W, 0)

    def food(self, left):
        half = "M-10 0Q-2 -8 11 0Q-2 {} -10 0Z"
        if left:
            return path(half.format(-2), "#5b5766", 1.8) + g(path(half.format(-2), "#5b5766", 1.8), 172, 0, 5)
        return path(half.format(8), "#5b5766", 2) + path("M-8 0Q-1 -4 8 0M-8 0Q-1 4 8 0", o=1.6, stroke="#e9e4d8")


# ------------------------------------------------------------------ on two


class Bird(Plain):
    """Subclasses stand(): the body with its feet at (x, y)s, and where the head goes."""

    hand, blush, face = B, 13, 15

    def ears_(self, flat, tx):
        return path("M-1 -16Q-4 -24 -7 -22M1 -16Q2 -25 5 -24", o=3)

    def tail(self, *a):
        return ""

    def leg(self, hx, hy, px, py, far=False, bend=0, w=8):
        shin = f"M{hx} {hy}L{px - 1} {py - 3}"
        o = (
            path(shin, o=7)
            + path(shin, o=3.4, stroke=P)
            + path(
                f"M{px - 5} {py}Q{px - 3} {py - 6} {px} {py - 5.6}Q{px + 8} {py - 4} {px + 9} {py}Q{px + 6.4} {py - 1.6} {px + 4.4} {py}Q{px + 2} {py - 1.6} {px} {py}Q{px - 2.4} {py - 1.6} {px - 5} {py}Z",
                P,
                2,
            )
        )
        return o + (path(shin, o=3.4, stroke="#000000", extra=' stroke-opacity="0.13"') if far else "")

    def feet(self):
        return "".join(
            path(
                f"M{x - 8} 91Q{x - 6} 84 {x} 84Q{x + 6} 84 {x + 8} 91Q{x + 5} 89 {x + 2.6} 91Q{x} 89 {x - 2.6} 91Q{x - 5} 89 {x - 8} 91Z",
                P,
                2.2,
            )
            for x in (39.5, 60.5)
        )

    def wing(self, x, y, r, s=1.0):
        """Hangs from its shoulder at x, y."""
        return g(
            path(
                f"M{x - 5} {y - 1}Q{x} {y - 6} {x + 5} {y}Q{x + 8} {y + 14} {x + 1} {y + 25}Q{x - 6} {y + 18} {x - 5} {y - 1}Z",
                self.feather,
            ),
            r,
            x,
            y,
            sx=s,
            sy=s,
        )

    feather = B

    def sit(
        self,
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
        o = (
            path(
                f"M{34 if left else 66} 80l{-14 if left else 14} {6 + 2 * math.sin(TAU * tailp)}l{12 if left else -12} 4Z",
                self.feather,
            )
            + back
        )
        o += (
            path(f"M50 50C{70 + breath} 52 {77 + breath} 90 64 90L36 90C{23 - breath} 90 {30 - breath} 52 50 50Z", B)
            + chest()
            + feet()
        )
        late = ""
        for s, a in ((-1, armL), (1, arm)):
            if a:
                late += tube(f"M{50 + s * 13} {64.0}Q{a[0]} {a[1]} {a[2]} {a[3]}", 8.6, self.feather)
            else:
                o += self.wing(50 + s * 15.5, 61, -s * (15 + 2 * breath))
        return (
            o
            + collar(50 + headx * 0.3, 57 + heady * 0.3, 0, 12)
            + head(50 + headx, 37 + heady + breath * 0.4, headrot, **hd)
            + held
            + late
            + over
        )

    def side(self, cyc, stride, lift, bob, gallop=False, tired=False, pitch=0.0, **hd):
        a = TAU * cyc
        steps = [
            (x + math.cos(a + p) * stride * 0.62, 91 - max(0.0, math.sin(a + p)) * lift * 0.8)
            for x, p in ((45, 0), (49, math.pi))
        ]
        lean = (15 if gallop else 9 if tired else 3) + 4 * math.sin(a)
        flap = 62 + 26 * math.sin(2 * a) if gallop else 12 + 10 * math.sin(a)
        body, x, y = self.stand(lean, (2 if tired else 0) + bob, steps, flap)
        hd.setdefault("turn", 4)
        return body + head(x, y + (5 if tired else 0), **hd)

    def crouch(self, k, tailw=0.0, **hd):
        body, x, y = self.stand(8 + 16 * k + 5 * tailw, 4 * k, ((38, 91), (54, 91)), 40 + 30 * k + 14 * tailw)
        hd.setdefault("turn", 4)
        return body + head(x, y + 5 * k, **hd)

    def air(self, k):
        lean, flap, up = ((34, 78, 3), (58, 96, 8), (4, 128, 4))[k]
        feet = (((38, 88), (43, 91)), ((41, 81), (44, 87)), ((52, 91), (59, 88)))[k]
        body, x, y = self.stand(lean, -up, feet, flap)
        return g(
            body + head(x, y, eyes=("open", "happy", "wide")[k], mouth="meow" if k else "smile", turn=5),
            dx=(-4, -17, 0)[k],
        )

    def stretch(self, k, **hd):
        body, x, y = self.stand(6 + 20 * k, 2 * k, ((40, 91), (52, 91)), 40 + 60 * k)
        return body + head(x, y + 4 * k, 6 * k, turn=5, **hd)

    def rump(self, b):
        return self.wing(47, 70 - b, 66, 0.9)

    def upside(self, k, **hd):
        w = math.sin(TAU * k)
        o = ell(43, 78, 24, 12.5, B) + ell(43, 73.5, 17, 6.5, W, 0)
        for x, ph in ((28, 0), (38, 1)):
            a = math.sin(TAU * k + ph * math.pi)
            o += self.kick(x, a)
        for x, ph in ((50, 0.5), (59, 1.5)):
            a = math.sin(TAU * k + ph * math.pi)
            o += tube(f"M{x} 73Q{x + 2} 62 {x + 3 + 7 * a} {55 + 2 * abs(a)}", 8, self.feather)
        return g(o + head(73, 73, 150 + 8 * w, **hd), dx=-3, dy=-5, cx=43, cy=92, sx=0.94, sy=0.94)

    def kick(self, x, a):
        px, py = x + 5 * a, 56 + 2.5 * abs(a)
        return (
            path(f"M{x} 70L{px} {py + 2}", o=7)
            + path(f"M{x} 70L{px} {py + 2}", o=3.4, stroke=P)
            + path(
                f"M{px - 7} {py - 4}Q{px - 5} {py + 4} {px} {py + 4}Q{px + 5} {py + 4} {px + 7} {py - 4}Q{px + 4} {py - 1.6} {px + 2.4} {py - 4}Q{px} {py - 1.6} {px - 2.4} {py - 4}Q{px - 4} {py - 1.6} {px - 7} {py - 4}Z",
                P,
                2,
            )
        )

    bill = 5.4, 3.2, 9  # half its width, its top, its tip

    def mouth_(self, mouth, tx):
        w, top, tip = self.bill
        upper = lambda y=0.0: path(
            f"M{tx - w} {top + 3 + y}Q{tx - w * 0.8} {top - 1.4 + y} {tx} {top - 1.4 + y}Q{tx + w * 0.8} {top - 1.4 + y} {tx + w} {top + 3 + y}Q{tx + w * 0.7} {tip + y} {tx} {tip + y}Q{tx - w * 0.7} {tip + y} {tx - w} {top + 3 + y}Z",
            N,
            1.8,
        )
        o = ""
        gape = {"yawn": 9, "meow": 6, "grin": 6.4, "pant": 5, "pant2": 6.4, "lick": 4, "teeth": 5}.get(mouth)
        if mouth == "puff":
            for s in (-1, 1):
                o += (
                    ell(tx + s * 11, 7.6, 7, 6, self.cheek, 0)
                    + ell(tx + s * 12, 7, 3.6, 2.6, BLUSH, 0, extra=' fill-opacity="0.8"')
                    + path(f"M{tx + s * 7} 13q{s * 9} 2 {s * 11} -6", o=1.6)
                )
        if gape:
            o += path(
                f"M{tx - w * 0.86} {top + 2}Q{tx - w * 0.8} {top + gape + 3.4} {tx} {top + gape + 3.6}Q{tx + w * 0.8} {top + gape + 3.4} {tx + w * 0.86} {top + 2}Z",
                N,
                1.8,
            )
            o += path(
                f"M{tx - w * 0.6} {top + 2}Q{tx - w * 0.56} {top + gape + 1.6} {tx} {top + gape + 1.8}Q{tx + w * 0.56} {top + gape + 1.6} {tx + w * 0.6} {top + 2}Z",
                MOUTH,
                0,
            )
            long = {"pant": 3, "pant2": 5.5, "lick": 4}.get(mouth, 0)
            o += (
                path(f"M{tx - 2} {top + gape - 1}h4v{long + 2}q-2 2.6 -4 0Z", TONGUE, 1.2)
                if long
                else ell(tx, top + gape, w * 0.4, 1.8, TONGUE, 0)
            )
            if mouth == "teeth":
                o += path(
                    f"M{tx - w * 0.6} {top + gape - 0.4}l{w * 0.3} -2l{w * 0.3} 2l{w * 0.3} -2l{w * 0.3} 2",
                    o=1.4,
                    stroke=WHITE,
                )
            return o + upper(-1.2)
        if mouth == "blep":
            o += path(f"M{tx - 2} {tip - 1.5}h4v3.4q-2 2.8 -4 0Z", TONGUE, 1.2)
        line = {"smile": 1, "blep": 1, "frown": -1.2}.get(mouth, 0)
        o += upper() + path(
            f"M{tx - w * 0.78} {tip - 2.8 - line}Q{tx} {tip - 1.6 + line} {tx + w * 0.78} {tip - 2.8 - line}", o=1.1
        )
        return o + (
            ell(tx - 1.8, top + 0.7, 0.7, 0.6, L, 0) + ell(tx + 1.8, top + 0.7, 0.7, 0.6, L, 0) if w > 7 else ""
        )

    cheek = B
    lump = ell(92, 84, 5.6, 7, SHELL, 2) + ell(90, 81, 1.3, 2, WHITE, 0, 20)


class Penguin(Bird):
    cheek = W
    eyes = 8.6, -1

    def lid(self, side):
        return W

    def skull(self):
        return ell(0, 0, 20.5, 18.5, B)

    def brow(self, tx):
        return "".join(ell(s * 14.8, 6, 4.4, 6.6, H, 0, s * 14) for s in (-1, 1))

    def muzzle(self, tx):
        return "".join(ell(s * 7.4 + tx * 0.6, -1, 8.8, 10, W, 0) for s in (-1, 1)) + ell(tx * 0.8, 8.4, 13, 8, W, 0)

    def chest(self):
        return path("M50 53C61 54 66 74 62 88.4H38C34 74 39 54 50 53Z", W, 0) + path(
            "M42 56Q50 62 58 56Q55 53 50 53Q45 53 42 56Z", H, 0
        )

    def stand(self, lean, down, steps, flap):
        by = 67 + down
        (nx, ny), (fx, fy) = steps
        o = self.leg(*turned(48, by + 16, lean, 46, 86), fx, fy, True) + self.leg(
            *turned(44, by + 16, lean, 46, 86), nx, ny
        )
        torso = (
            path(f"M33 {by + 14}l-8 8l12 0Z", B)
            + self.wing(56, by - 11, -flap * 0.8, 0.86)
            + ell(46, by, 17.5, 21, B)
            + ell(52.5, by + 2, 10.6, 16.6, W, 0)
            + self.wing(43, by - 12, flap, 0.94)
        )
        x, y = turned(53, by - 28, lean, 46, 86)
        cx, cy = turned(50, by - 13, lean, 46, 86)
        return o + g(torso, lean, 46, 86) + collar(cx, cy, lean - 6, 10), x, y

    def collar(self, x, y, rot=0, w=11.0):  # a scarf: it is cold where it comes from
        end = path(f"M{x - w * 0.5} {y + 3}l-4 13l7.4 1.6l3 -13Z", C, 2.4)
        return g(
            end + path(f"M{x - w} {y}q{w} 6 {2 * w} 0", o=9.4) + path(f"M{x - w} {y}q{w} 6 {2 * w} 0", o=5.4, stroke=C),
            rot,
            x,
            y,
        )


class Duck(Bird):
    bill, eyes, feather = (9.4, 3.8, 11.4), (8.8, -2.6), S

    def skull(self):
        return ell(0, 0, 19.5, 18, B)

    def muzzle(self, tx):
        return ""

    def chest(self):
        return ell(50, 73, 13, 14, W, 0)

    def stand(self, lean, down, steps, flap):
        by = 70 + down
        (nx, ny), (fx, fy) = steps
        o = self.leg(*turned(46, by + 10, lean * 0.7, 44, 86), fx, fy, True) + self.leg(
            *turned(42, by + 10, lean * 0.7, 44, 86), nx, ny
        )
        torso = path(f"M24 {by - 2}Q16 {by - 6} 12 {by - 16}Q24 {by - 15} 34 {by - 9}Z", B) + path(
            f"M48 {by - 8}L56 {by - 22}L68 {by - 14}L62 {by + 4}Z", B
        )
        torso += path(
            f"M50 {by - 12}Q64 {by - 6} 62 {by + 4}Q58 {by + 14} 42 {by + 14}Q22 {by + 14} 20 {by}Q22 {by - 8} 34 {by - 10}Q44 {by - 11} 50 {by - 12}Z",
            B,
        ) + ell(46, by + 7, 13, 4.4, W, 0)
        torso += self.wing(48, by - 5, 62 + (flap - 12) * 0.9, 0.92)
        x, y = turned(63, by - 25, lean * 0.7, 44, 86)
        cx, cy = turned(57, by - 11, lean * 0.7, 44, 86)
        return o + g(torso, lean * 0.7, 44, 86) + collar(cx, cy, lean * 0.7 - 8, 9), x, y

    def food(self, left):
        if left:
            return "".join(
                ell(x, y, r, r * 0.8, "#e2b36f", 1.4)
                for x, y, r in ((-6, 2, 2.4), (0, -2, 2), (5, 2, 2.8), (9, -2, 1.6))
            )
        return path("M-10 -6Q-13 -11 -5 -10H6Q13 -11 10 -6V9H-10Z", "#c98a45", 2.2) + path(
            "M-7.4 -5.4Q-9 -8 -4 -7.6H5Q9 -8 7.4 -5.4V6.6H-7.4Z", "#ffe3b0", 0
        )


animals = dict(
    cat=Cat,
    dog=Dog,
    panda=Panda,
    frog=Frog,
    rabbit=Rabbit,
    fox=Fox,
    penguin=Penguin,
    duck=Duck,
    pig=Pig,
    koala=Koala,
    monkey=Monkey,
    raccoon=Raccoon,
    hamster=Hamster,
)
