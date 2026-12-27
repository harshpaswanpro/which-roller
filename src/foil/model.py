"""Find the dirty roller from the places of the holes in a piece of foil."""

import math

MASK = 0xFFFFFFFF


class Luck:
    """The same small random generator as in web/model.js."""

    def __init__(self, seed):
        self.s = seed * 2654435761 & MASK

    def u(self):
        self.s = self.s + 0x6D2B79F5 & MASK
        t = self.s
        t = (t ^ t >> 15) * (t | 1) & MASK
        t = (t ^ t + ((t ^ t >> 7) * (t | 61) & MASK)) & MASK
        return ((t ^ t >> 14) & MASK) / 4294967296

    def n(self):
        return math.sqrt(-2 * math.log(1 - self.u())) * math.cos(2 * math.pi * self.u())


def turn(c, i):
    """Foil that passes during one turn of roller i, in millimetres."""
    return math.pi * c["rollers"][i]


def case(c, seed, dirty=None):
    """One piece of foil. dirty: the roller to blame, or -1 for dust only."""
    r = Luck(seed)
    a, b = r.u(), r.u()
    if dirty is None:
        dirty = -1 if a < c["none"] else min(len(c["rollers"]) - 1, int(b * len(c["rollers"])))
    holes = []
    if dirty >= 0:
        x = r.u() * turn(c, dirty)
        while x < c["view"]:
            if r.u() < c["seen"]:
                holes.append(x + c["shake"] * r.n())
            x += turn(c, dirty)
    k, p, end = 0, r.u(), math.exp(-c["dust"])    # a random number of dust holes
    while p > end:
        k += 1
        p *= r.u()
    holes += [r.u() * c["view"] for _ in range(k)]
    return {"dirty": dirty, "holes": sorted(h for h in holes if 0 <= h <= c["view"])}


def fit(c, holes, i):
    """Lay the turns of roller i over the foil in the best place. Gives (score, holes that fit, turns, start)."""
    step, best = turn(c, i), (-1e9, 0, 1, 0.0)
    for h in holes:
        start = h % step
        n = int((c["view"] - start) / step) + 1
        hit = sum(any(abs(start + k * step - x) <= c["close"] for x in holes) for k in range(n))
        score = hit - 0.5 * (n - hit)
        if score > best[0]:
            best = (score, hit, n, start)
    return best


def comb(c, holes):
    """The roller whose turns fit best, or -1 if none fits well enough."""
    if not holes:
        return -1
    f = [fit(c, holes, i) for i in range(len(c["rollers"]))]
    i = max(range(len(f)), key=lambda k: f[k][0])
    return i if f[i][1] / f[i][2] >= c["least"] and f[i][1] >= 4 else -1


def gap(c, holes):
    """The quick way: the middle distance between two neighbours."""
    d = sorted(b - a for a, b in zip(holes, holes[1:]))
    if not d:
        return -1
    return min(range(len(c["rollers"])), key=lambda i: abs(turn(c, i) - d[len(d) // 2]))


def minutes(c, plan, x):
    """Minutes that the line stands still."""
    n, d = len(c["rollers"]), x["dirty"]
    everything = c["stop"] + n * c["clean"]
    if plan == "all":
        return everything
    if plan == "order":    # from the end of the line, one after the other
        return everything if d < 0 else c["stop"] + (n - d) * c["clean"]
    g = (comb if plan == "comb" else gap)(c, x["holes"])
    if g < 0:
        return 0 if d < 0 else everything
    if g == d:
        return c["stop"] + c["clean"]
    return everything if d < 0 else c["stop"] + c["clean"] * (1 + n - d - (g > d))


def many(c, n=None):
    n = n or c["cases"]
    t = {p: 0.0 for p in ("all", "order", "gap", "comb")}
    right = {"gap": 0, "comb": 0}
    blamed = 0
    for s in range(1001, 1001 + n):    # cases that I did not use to choose the settings
        x = case(c, s)
        for p in t:
            t[p] += minutes(c, p, x)
        right["gap"] += gap(c, x["holes"]) == x["dirty"]
        right["comb"] += comb(c, x["holes"]) == x["dirty"]
        blamed += x["dirty"] >= 0
    return {"minutes": {p: v / n for p, v in t.items()}, "right": {p: 100 * v / n for p, v in right.items()}, "roller_cases": 100 * blamed / n}
