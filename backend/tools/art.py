"""Vector ornaments of the themes, each computed from scratch. An ornament fills any box: (w, h) in hundredths of an inch -> [(path, fill, line, width)]."""

import math
import random

K = 0.5523


def circ(cx, cy, r):
    k = r * K
    return (f"M {cx - r:.1f} {cy:.1f} C {cx - r:.1f} {cy - k:.1f} {cx - k:.1f} {cy - r:.1f} {cx:.1f} {cy - r:.1f} C {cx + k:.1f} {cy - r:.1f} {cx + r:.1f} {cy - k:.1f} {cx + r:.1f} {cy:.1f} "
            f"C {cx + r:.1f} {cy + k:.1f} {cx + k:.1f} {cy + r:.1f} {cx:.1f} {cy + r:.1f} C {cx - k:.1f} {cy + r:.1f} {cx - r:.1f} {cy + k:.1f} {cx - r:.1f} {cy:.1f} Z")


def poly(pts, close=True):
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")


def box(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def smooth(pts):
    """A soft curve through the points, left to right."""
    d = f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        m = (x0 + x1) / 2
        d += f" C {m:.1f} {y0:.1f} {m:.1f} {y1:.1f} {x1:.1f} {y1:.1f}"
    return d


def land(w, h, heights):
    n = len(heights) - 1
    return smooth([(w * i / n, h * v) for i, v in enumerate(heights)]) + f" L {w:.1f} {h:.1f} L 0 {h:.1f} Z"


def hills(w, h):
    r, flat = min(w, h) * 0.13, min(1, w / h * 1.1)  # a tall box gets hills, not spikes

    def low(w, h, heights):
        return land(w, h, [1 - (1 - v) * flat for v in heights])
    sun = [(circ(w * 0.72, max(h * (1 - .76 * flat), r), r), "accent3", None, 0)] if h > 60 else []
    return [*sun, (low(w, h, [.62, .38, .56, .30, .52, .42]), "accent2", None, 0),
            (low(w, h, [.70, .74, .52, .68, .60, .74]), "accent1", None, 0), (low(w, h, [.92, .80, .88, .78, .90, .82]), "accent6", None, 0)]


def waves(w, h):
    out, step = [], min(h * 0.6, 150)
    n = max(int(w / step), 2)
    for k, (color, base) in enumerate((("bg2", .14), ("accent3", .34), ("accent2", .55), ("accent1", .76))):
        out.append((land(w, h, [base + (.09 if (i + k) % 2 else -.03) for i in range(n + 1)]), color, None, 0))
    return out


def leaf(x, y, a, size):
    c, s = math.cos(a), math.sin(a)

    def p(u, v):
        return f"{x + (u * c - v * s) * size:.1f} {y + (u * s + v * c) * size:.1f}"
    return f"M {p(0, 0)} C {p(.25, -.32)} {p(.7, -.3)} {p(1, 0)} C {p(.7, .3)} {p(.25, .32)} {p(0, 0)} Z"


def fern(w, h):
    out, wide = [], w > h
    long, across = (w, h) if wide else (h, w)
    stems = max(round(across / 190), 1)
    for s in range(stems):
        mid, pairs, a, b = across * (s + .5) / stems, max(int(long / 62), 3), [], []
        size = min(across / stems * .52, 105)
        for i in range(pairs):
            t = long * (i + .6) / (pairs + .5)
            grow = size * (1 - .45 * i / pairs)
            for sign, box_ in ((1, a), (-1, b)):
                x, y, turn = (t, mid, sign * .85) if wide else (mid, long - t, -math.pi / 2 + sign * .85)
                box_.append(leaf(x, y, turn, grow))
        color = "accent1" if s % 2 == 0 else "accent3"
        out += [(" ".join(a), color, None, 0), (" ".join(b), "accent2", None, 0)]
        out.append((poly([(0, mid), (long, mid)] if wide else [(mid, long), (mid, 0)], False), None, "accent6", 2))
    return out


def cells(w, h):
    rnd, placed, big = random.Random(7), [], min(max(w, h) * .2, min(w, h) * .46)
    for _ in range(4000):
        r = big * rnd.uniform(.5 if min(w, h) < 150 else .22, 1) if placed else big
        if r * 2 > min(w, h):
            continue
        x, y = rnd.uniform(r, w - r), rnd.uniform(r, h - r)
        if all(math.hypot(x - a, y - b) > r + c + big * .06 for a, b, c in placed):
            placed.append((x, y, r))
    a, b = placed[::2], placed[1::2]
    return [(" ".join(circ(*c) for c in a), "accent2", None, 0), (" ".join(circ(*c) for c in b), "accent3", None, 0),
            (" ".join(circ(x, y, r * .8) for x, y, r in placed), None, "bg1", 1.5), (" ".join(circ(x + r * .18, y - r * .12, r * .3) for x, y, r in placed), "accent1", None, 0)]


def temple(w, h):
    u = min(w / 10, h / 8)
    x, y, n = (w - 10 * u) / 2, h - 8 * u, 5
    body = [poly([(x, y + 2.4 * u), (x + 5 * u, y + .2 * u), (x + 10 * u, y + 2.4 * u)]), box(x + .3 * u, y + 2.6 * u, 9.4 * u, .5 * u), box(x + .1 * u, y + 7 * u, 9.8 * u, .4 * u), box(x, y + 7.55 * u, 10 * u, .45 * u)]
    cols = [box(x + (.75 + i * 1.85) * u, y + 3.3 * u, 1.1 * u, 3.5 * u) for i in range(n)]
    flutes = [box(x + (1.02 + i * 1.85 + j * .33) * u, y + 3.6 * u, .1 * u, 2.9 * u) for i in range(n) for j in range(2)]
    return [(" ".join(body), "accent1", None, 0), (" ".join(cols), "accent2", None, 0), (" ".join(flutes), "accent1", None, 0), (circ(x + 5 * u, y + 1.55 * u, .42 * u), "accent3", None, 0)]


def colonnade(w, h):
    """The temple's row of columns for a narrow strip."""
    n = max(int(w / 45), 2) if w > h else 2
    if w <= h:
        return [(" ".join(box(w * (.12 + .3 * i), 0, w * .16, h) for i in range(3)), "accent2", None, 0)]
    return [(box(0, 0, w, h * .16) + " " + box(0, h * .84, w, h * .16), "accent1", None, 0), (" ".join(box(w * (i + .25) / n, h * .22, w / n * .5, h * .56) for i in range(n)), "accent2", None, 0)]


def shelf(w, h):
    rnd, x, items = random.Random(4), 0.0, {c: [] for c in ("accent1", "accent2", "accent3", "accent6")}
    bands, rows = [], max(round(h / 330), 1)
    rh = h / rows
    for r in range(rows):
        x, i = 0.0, r
        while x < w - 12:
            bw = min(rnd.choice((26, 34, 42, 52)) * min(rh / 260, 1.1), w - x)
            bh = rh * rnd.uniform(.66, .92)
            top = rh * (r + 1) - bh - rh * .035
            items[list(items)[i % 4]].append(box(x, top, bw - 3, bh))
            bands.append(box(x, top + bh * .14, bw - 3, bh * .035))
            bands.append(box(x, top + bh * .8, bw - 3, bh * .035))
            x, i = x + bw, i + 1 + (rnd.random() < .3)
    return [(" ".join(v), k, None, 0) for k, v in items.items() if v] + [(" ".join(bands), "bg2", None, 0), (" ".join(box(0, rh * (r + 1) - rh * .035, w, rh * .035) for r in range(rows)), "tx1", None, 0)]


def ruled(w, h):
    n = max(int(h / 38), 1)
    lines = " ".join(poly([(0, h * (i + 1) / (n + 1)), (w, h * (i + 1) / (n + 1))], False) for i in range(n))
    if w < 200 or w > 700:
        return [(lines, None, "accent3", 1)]
    holes = " ".join(circ(w * .12, h * (i + .5) / 6, 11) for i in range(6))
    return [(box(0, 0, w, h), "bg2", None, 0), (lines, None, "accent3", 1), (poly([(w * .24, 0), (w * .24, h)], False), None, "accent2", 2), (holes, "bg1", None, 0), (holes, None, "accent3", 1)]


def growth(w, h):
    n = max(min(int(w / 62), 14), 3)
    v = [.22 + .66 * (i / (n - 1)) ** 1.35 + (.05 if i % 3 == 1 else 0) for i in range(n)]
    s = w / n
    pts = [(s * (i + .42), h - h * min(x + .06, .97)) for i, x in enumerate(v)]
    return [(" ".join(box(s * i, h - h * x * .86, s * .8, h * x * .86) for i, x in enumerate(v) if i % 2 == 0), "accent2", None, 0),
            (" ".join(box(s * i, h - h * x * .86, s * .8, h * x * .86) for i, x in enumerate(v) if i % 2), "accent1", None, 0),
            (poly(pts, False), None, "accent3", 3), (" ".join(circ(x, y, min(s * .13, 9)) for x, y in pts), "accent3", None, 0)]


def rings(w, h):
    r, n = min(w, h) / 2 - 2, 7
    return [(" ".join(circ(w / 2, h / 2 + (r * .5 * i / n), r * (1 - i / n)) if i else circ(w / 2, h / 2, r) for i in range(n)), None, "accent1", 1.5), (circ(w / 2, h / 2 + r * .5, r * .1), "accent1", None, 0)]


def halo(w, h):
    r = min(w, h) / 2
    return [(circ(w / 2, h / 2, r), "accent1", None, 0), (circ(w / 2 + r * .16, h / 2 - r * .1, r * .78), "bg1", None, 0)]


def arcs(w, h):
    r = min(w, h * 2) / 2
    k = r * K
    y = h
    return [(f"M {w / 2 - r:.1f} {y} C {w / 2 - r:.1f} {y - k:.1f} {w / 2 - k:.1f} {y - r:.1f} {w / 2:.1f} {y - r:.1f} C {w / 2 + k:.1f} {y - r:.1f} {w / 2 + r:.1f} {y - k:.1f} {w / 2 + r:.1f} {y} Z", "accent2", None, 0)]


def brackets(w, h):
    s = min(w, h) * .3
    return [(" ".join(poly(p, False) for p in ([(0, s), (0, 0), (s, 0)], [(w - s, 0), (w, 0), (w, s)], [(w, h - s), (w, h), (w - s, h)], [(s, h), (0, h), (0, h - s)])), None, "accent1", 2.5)]


def circuit(w, h):
    rnd, wires, pads, holes = random.Random(11), [], [], []
    n = max(int(max(w, h) / 34), 2)
    for i in range(n):
        if w >= h:
            x, end, bend = w * (i + .5) / n, h * rnd.uniform(.3, .92), rnd.choice((-1, 1)) * min(w / n * .5, 17)
            pts = [(x, 0), (x, end * .5), (x + bend, end * .5 + abs(bend)), (x + bend, end)]
        else:
            y, end, bend = h * (i + .5) / n, w * rnd.uniform(.35, .92), rnd.choice((-1, 1)) * min(h / n * .5, 17)
            pts = [(w, y), (w - end * .5, y), (w - end * .5 - abs(bend), y + bend), (w - end, y + bend)]
        x, y = min(max(pts[-1][0], 7), w - 7), min(max(pts[-1][1], 7), h - 7)
        wires.append(poly([*pts[:-1], (x, y)], False))
        pads.append(circ(x, y, 7))
        holes.append(circ(x, y, 3))
    return [(" ".join(wires), None, "accent2", 2), (" ".join(pads), "accent1", None, 0), (" ".join(holes), "bg1", None, 0)]


def hexes(w, h):
    r = max(min(w, h) / 6.4, 20) if min(w, h) > 130 else min(w, h) / 2.2
    a, full, soft, line, row, y = r * math.sqrt(3), [], [], [], 0, r
    while y + r <= h + 1:
        x, i = a / 2 + (a / 2 if row % 2 else 0), 0
        while x + a / 2 <= w + 1:
            p = poly([(x + r * .92 * math.sin(math.pi / 3 * k), y - r * .92 * math.cos(math.pi / 3 * k)) for k in range(6)])
            (full if (i * 3 + row * 5) % 7 == 0 else soft if (i * 2 + row) % 5 == 0 else line).append(p)
            x, i = x + a, i + 1
        y, row = y + r * 1.5, row + 1
    return [x for x in ((" ".join(full), "accent1", None, 0), (" ".join(soft), "accent2", None, 0), (" ".join(line), None, "accent2", 1.5)) if x[0]]


def sines(w, h):
    out = []
    for k, (color, lw) in enumerate((("accent3", 1.25), ("accent3", 1.25), ("accent2", 2), ("accent1", 3.5))):
        n, turns, amp = 80, max(w / 330, 1), h * (.2 + .085 * k)
        out.append((poly([(w * i / n, h / 2 + amp * math.sin(2 * math.pi * turns * i / n + k * .75) * math.sin(math.pi * i / n)) for i in range(n + 1)], False), None, color, lw))
    return out


def blueprint(w, h):
    r = min(w, h) * .36
    cx, cy, teeth, pts = w / 2, h / 2, 12, []
    for i in range(teeth):
        for f, q in ((-.3, .82), (-.2, 1), (.2, 1), (.3, .82)):
            a = 2 * math.pi * (i + f) / teeth
            pts.append((cx + r * q * math.sin(a), cy - r * q * math.cos(a)))
    dims = [poly([(cx - r, cy + r * 1.22), (cx + r, cy + r * 1.22)], False), poly([(cx - r, cy + r * 1.12), (cx - r, cy + r * 1.32)], False), poly([(cx + r, cy + r * 1.12), (cx + r, cy + r * 1.32)], False),
            poly([(cx - r * 1.3, cy), (cx + r * 1.3, cy)], False), poly([(cx, cy - r * 1.3), (cx, cy + r * 1.1)], False)]
    return [(poly(pts), None, "accent1", 3), (circ(cx, cy, r * .55) + " " + circ(cx, cy, r * .2), None, "accent1", 2.25), (" ".join(dims), None, "accent3", 1), (circ(cx, cy, r * .68), None, "accent3", 1)]


def ikat(w, h):
    s, out = min(max(min(w, h) / 2.2, 40), 150), {"accent1": [], "accent3": [], "accent2": [], "bg1": []}
    cols, rows = max(round(w / s), 1), max(round(h / (s * 1.5)), 1)
    cw, ch = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            x, y = cw * (i + .5), ch * (j + .5)
            for q, color in ((1, "accent1"), (.74, "accent3"), (.52, "accent2"), (.24, "bg1")):
                a, b, m = cw * .5 * q, ch * .5 * q, 5
                right = [(a * k / m, b * (m - k) / m) for k in range(m + 1)]
                step = [p for (x0, y0), (x1, y1) in zip(right, right[1:]) for p in ((x0, y0), (x1, y0))] + [right[-1]]
                out[color].append(poly([(x + u, y - v) for u, v in step] + [(x + u, y + v) for u, v in step[::-1]] + [(x - u, y + v) for u, v in step] + [(x - u, y - v) for u, v in step[::-1]]))
    return [(" ".join(v), k, None, 0) for k, v in out.items()]


def tiles(w, h):
    s = min(max(min(w, h) / 3, 34), 95)
    cols, rows = max(int(w / s), 1), max(int(h / s), 1)
    cw, ch, stars, inner, cross = w / cols, h / rows, [], [], []
    for i in range(cols):
        for j in range(rows):
            x, y, r = cw * (i + .5), ch * (j + .5), min(cw, ch) * .5
            for q, o in ((1, stars), (.42, inner)):
                o.append(poly([(x + r * q * (1 if k % 2 == 0 else .765) * math.sin(math.pi / 8 * k), y - r * q * (1 if k % 2 == 0 else .765) * math.cos(math.pi / 8 * k)) for k in range(16)]))
            if i and j:
                x, y, d = cw * i, ch * j, r * .4
                cross.append(poly([(x, y - d), (x + d, y), (x, y + d), (x - d, y)]))
    return [x for x in ((" ".join(stars), "accent1", None, 0), (" ".join(inner), "accent3", None, 0), (" ".join(cross), "accent2", None, 0)) if x[0]]


def scroll(w, h):
    """A manuscript page: double border and curls in the corners."""
    s, out = min(w, h) * .24, []
    for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        def p(u, v, sx=sx, sy=sy):
            return f"{(w - u if sx else u):.1f} {(h - v if sy else v):.1f}"
        out += [f"M {p(8, s)} C {p(8, s * .4)} {p(s * .4, 8)} {p(s, 8)}", f"M {p(8, s * .7)} C {p(s * .5, s * .7)} {p(s * .7, s * .5)} {p(s * .7, 8)}",
                f"M {p(s * .2, s * .2)} C {p(s * .5, s * .1)} {p(s * .6, s * .45)} {p(s * .36, s * .42)}", f"M {p(s * .2, s * .2)} C {p(s * .1, s * .5)} {p(s * .45, s * .6)} {p(s * .42, s * .36)}"]
    return [(box(1, 1, w - 2, h - 2), None, "accent1", 2.25), (box(8, 8, w - 16, h - 16), None, "accent1", .75), (" ".join(out), None, "accent2", 1.75)]


def arcade(w, h):
    n = max(round(w / max(h * .62, 60)), 1)
    s, outer, inner, line = w / n, [], [], []
    for i in range(n):
        for q, o in ((.44, outer), (.3, inner)):
            x, top = s * (i + .5), h * (.06 if q > .4 else .24)
            a, spring = s * q, h * .5
            o.append(f"M {x - a:.1f} {h:.1f} L {x - a:.1f} {spring:.1f} C {x - a:.1f} {top + (spring - top) * .35:.1f} {x - a * .45:.1f} {top + (spring - top) * .2:.1f} {x:.1f} {top:.1f} C {x + a * .45:.1f} {top + (spring - top) * .2:.1f} {x + a:.1f} {top + (spring - top) * .35:.1f} {x + a:.1f} {spring:.1f} L {x + a:.1f} {h:.1f} Z")
        line.append(circ(s * (i + .5), h * .15, min(s, h) * .02))
    return [(" ".join(outer), "accent1", None, 0), (" ".join(inner), "accent2", None, 0), (" ".join(line), "accent3", None, 0)]


def bauhaus(w, h):
    s = min(w, h) / max(round(min(w, h) / 165), 1)
    cols, rows, names = max(round(w / s), 1), max(round(h / s), 1), ("accent1", "accent2", "accent3", "accent4", "tx1")
    cw, ch, under, over = w / cols, h / rows, {c: [] for c in names}, {c: [] for c in names}
    for i in range(cols):
        for j in range(rows):
            x, y, k = cw * i, ch * j, (i * 3 + j * 5 + i * j) % 5
            a, b = names[(i + 2 * j) % 5], names[(i + 2 * j + 2) % 5]
            if k == 0:  # quarter circle
                under[a].append(box(x, y, cw, ch))
                over[b].append(f"M {x:.1f} {y + ch:.1f} L {x:.1f} {y:.1f} C {x + cw * K:.1f} {y:.1f} {x + cw:.1f} {y + ch * (1 - K):.1f} {x + cw:.1f} {y + ch:.1f} Z")
            elif k == 1:
                over[b].append(circ(x + cw / 2, y + ch / 2, min(cw, ch) * .46))
            elif k == 2:
                under[a].append(poly([(x, y + ch), (x + cw, y + ch), (x + cw, y)]))
            elif k == 3:
                under[a].append(box(x, y, cw, ch / 2))
                over[b].append(box(x, y + ch / 2, cw, ch / 2))
            else:
                under[a].append(f"M {x + cw:.1f} {y:.1f} L {x + cw:.1f} {y + ch:.1f} C {x + cw * (1 - K):.1f} {y + ch:.1f} {x:.1f} {y + ch * K:.1f} {x:.1f} {y:.1f} Z")
    return [(" ".join(v), k, None, 0) for part in (under, over) for k, v in part.items() if v]


def slants(w, h):
    s, out = max(min(w, h) * .3, 26), {"accent1": [], "accent2": [], "accent3": []}
    n, names = int((w + h) / s) + 1, list(out)
    for i in range(n):
        if i % 4 == 3:
            continue
        a, b = s * i, s * i + s * .72
        pts = [(min(a, w), max(0, a - w)), (min(b, w), max(0, b - w)), (max(0, b - h), min(b, h)), (max(0, a - h), min(a, h))]
        if a < w < b:
            pts.insert(1, (w, 0))
        if a < h < b:
            pts.insert(-1, (0, h))
        if a < w + h:
            out[names[i % 3]].append(poly([(min(max(x, 0), w), min(max(y, 0), h)) for x, y in pts]))
    return [(" ".join(v), k, None, 0) for k, v in out.items() if v]


def bubbles(w, h):
    spots = [(.04, .04, .6, .36, "accent1", 0), (.36, .48, .6, .3, "accent2", 1), (.08, .84, .4, .15, "accent3", 0)] if h > w * .6 else [(.01, .08, .3, .7, "accent1", 0), (.35, .08, .3, .7, "accent2", 1), (.69, .08, .3, .7, "accent3", 0)]
    out, dots = [], []
    for x, y, bw, bh, color, right in spots:
        x, y, bw, bh = x * w, y * h, bw * w, bh * h
        r = min(bw, bh) * .28
        k = r * (1 - K)
        out.append((f"M {x + r:.1f} {y:.1f} L {x + bw - r:.1f} {y:.1f} C {x + bw - k:.1f} {y:.1f} {x + bw:.1f} {y + k:.1f} {x + bw:.1f} {y + r:.1f} L {x + bw:.1f} {y + bh - r:.1f} C {x + bw:.1f} {y + bh - k:.1f} {x + bw - k:.1f} {y + bh:.1f} {x + bw - r:.1f} {y + bh:.1f} "
                    f"L {x + r:.1f} {y + bh:.1f} C {x + k:.1f} {y + bh:.1f} {x:.1f} {y + bh - k:.1f} {x:.1f} {y + bh - r:.1f} L {x:.1f} {y + r:.1f} C {x:.1f} {y + k:.1f} {x + k:.1f} {y:.1f} {x + r:.1f} {y:.1f} Z", color, None, 0))
        tx = x + bw * (.74 if right else .26)
        out.append((poly([(tx - r * .5, y + bh - 2), (tx + r * .5, y + bh - 2), (tx + (r * .6 if right else -r * .6), min(y + bh + r * .8, h))]), color, None, 0))
        dots += [circ(x + bw * (.32 + .18 * i), y + bh / 2, min(bw, bh) * .06) for i in range(3)]
    return [*out, (" ".join(dots), "bg1", None, 0)]


def halftone(w, h):
    s = 22 if min(w, h) < 200 else 34
    cols, rows, a, b = int(w / s), int(h / s), [], []
    for i in range(cols):
        for j in range(rows):
            t = ((i + .5) / cols * .6 + (j + .5) / rows * .4) if min(cols, rows) > 3 else (i + j + .5) / (cols + rows)
            r = s * .5 * min(max(t, .12), .92)
            (a if (i + j) % 5 else b).append(circ(s * (i + .5) + (w - cols * s) / 2, s * (j + .5) + (h - rows * s) / 2, r))
    return [(" ".join(a), "accent1", None, 0), (" ".join(b) or circ(3, 3, 2), "accent2", None, 0)]


def glow(color, x, y, reach):
    """A soft light: strongest at (x, y) in per cent of the box, gone at `reach` per cent of the way to the edge."""
    def stop(pos, alpha):
        return f'<a:gs pos="{pos * 1000}"><a:schemeClr val="{color}"><a:alpha val="{alpha * 1000}"/></a:schemeClr></a:gs>'
    return (f'<a:gradFill rotWithShape="1"><a:gsLst>{stop(0, 100)}{stop(reach // 2, 55)}{stop(reach, 0)}{stop(100, 0)}</a:gsLst>'
            f'<a:path path="circle"><a:fillToRect l="{x * 1000}" t="{y * 1000}" r="{(100 - x) * 1000}" b="{(100 - y) * 1000}"/></a:path></a:gradFill>')


def dawn(w, h):
    full, wide = box(0, 0, w, h), w > h
    lights = (("accent2", 88, 100, 78), ("accent1", 100, 62, 58), ("accent3", 96, 96, 34)) if wide else (("accent2", 50, 100, 80), ("accent1", 80, 72, 60), ("accent3", 45, 98, 36))
    return [*((full, glow(*g), None, 0) for g in lights)]


def press(w, h):
    """Columns of a newspaper page: a headline, text lines and two pictures."""
    n = max(round(w / 150), 1)
    s, lines, pics = w / n, [], []
    for i in range(n):
        x, cw, y = s * i + s * .08, s * .84, h * .06
        picture = 1 + i % 2 * 2
        for part in range(max(round(h / 180), 1) * 2):
            if part % 4 == picture:
                ph = min(cw * .62, h * .3)
                if y + ph < h * .96:
                    pics.append(box(x, y, cw, ph))
                y += ph + 14
                continue
            for k in range(6):
                if y + 6 < h * .96:
                    lines.append(box(x, y, cw * (.6 if k == 5 else 1), 5))
                y += 13
            y += 10
    return [(" ".join(lines), "accent3", None, 0), (" ".join(pics), "tx1", None, 0), (box(0, 0, w, h * .012 + 2), "accent1", None, 0)]


def metro(w, h):
    """Lines of an underground map with round bends and stations."""
    wide = w >= h
    u, v = (w, h) if wide else (h, w)

    def p(a, b):
        return f"{a:.1f} {b:.1f}" if wide else f"{b:.1f} {a:.1f}"
    out, stops, r, lw = [], [], min(v * .13, u * .06), max(min(v / 22, 11), 4)
    for color, y0, y1, bend in (("accent3", .88, .34, .3), ("accent2", .12, .62, .52), ("accent1", .5, .88, .74)):
        a, b, x, sign = v * y0, v * y1, u * bend, 1 if y1 > y0 else -1
        out.append((f"M {p(0, a)} L {p(x - r, a)} C {p(x - r * .45, a)} {p(x, a + sign * r * .45)} {p(x, a + sign * r)} L {p(x, b - sign * r)} C {p(x, b - sign * r * .45)} {p(x + r * .45, b)} {p(x + r, b)} L {p(u, b)}", None, color, lw))
        for k in range(1, max(int(u / 170), 2) + 1):
            t = u * k / (max(int(u / 170), 2) + 1)
            if abs(t - x) > r * 1.6:
                stops.append((t, a if t < x else b))
    dots = " ".join(circ(*((a, b) if wide else (b, a)), lw * 1.05) for a, b in stops)
    return [*out, (dots, "bg1", None, 0), (dots, None, "tx1", lw * .4)]


def pebble(cx, cy, rx, ry, w, h, bumps):
    """A soft closed shape that never leaves the box."""
    n = len(bumps)
    pts = [(cx + rx * b * math.cos(2 * math.pi * i / n), cy + ry * b * math.sin(2 * math.pi * i / n)) for i, b in enumerate(bumps)]

    def c(x, y):
        return f"{min(max(x, 0), w):.1f} {min(max(y, 0), h):.1f}"
    d = f"M {c(*pts[0])}"
    for i in range(n):
        a, b, e, f = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        d += f" C {c(b[0] + (e[0] - a[0]) / 6, b[1] + (e[1] - a[1]) / 6)} {c(e[0] - (f[0] - b[0]) / 6, e[1] - (f[1] - b[1]) / 6)} {c(*e)}"
    return d + " Z"


def dunes(w, h):
    if w > h * 2.5:
        return [(land(w, h, [.5, .2, .45, .12, .4]), "bg2", None, 0), (land(w, h, [.9, .55, .7, .4, .75]), "accent3", None, 0), (land(w, h, [.7, .92, .74, .95, .62]), "accent2", None, 0)]
    x, k = (.86, .62) if w > h else (.72, 1)  # beside a title the shapes keep to the right
    return [(pebble(w * x, h * .2, w * .62 * k, h * .42, w, h, [1, .85, 1.05, .8, 1, .9]), "bg2", None, 0), (pebble(w * (x + .02), h * .86, w * .5 * k, h * .42, w, h, [1, .9, 1.1, .85, 1.05, 1]), "accent3", None, 0),
            (pebble(w * .98, h * .5, w * .34 * k, h * .3, w, h, [1, 1.05, .85, 1, 1.1, .8]), "accent2", None, 0)]


def smiles(w, h):
    """A sun, a cloud and a pencil with faces."""
    if w > h * 1.8:
        s, spots = min(h * .42, w / 7), [(w * .18, h * .52), (w * .5, h * .55), (w * .82, h * .5)]
    elif h > w * 1.5:
        s, spots = min(w * .4, h / 7.5), [(w * .5, h * .18), (w * .5, h * .5), (w * .5, h * .81)]
    else:
        s, spots = min(w, h) * .25, [(w * .7, h * .27), (w * .32, h * .5), (w * .72, h * .76)]
    (sx, sy), (cx, cy), (px, py) = spots
    rays = " ".join(poly([(sx + s * .74 * math.cos(a - .17), sy + s * .74 * math.sin(a - .17)), (sx + s * 1.05 * math.cos(a), sy + s * 1.05 * math.sin(a)), (sx + s * .74 * math.cos(a + .17), sy + s * .74 * math.sin(a + .17))]) for a in (math.pi / 6 * i for i in range(12)))
    cloud = [circ(cx - s * .55, cy + s * .12, s * .4), circ(cx - s * .08, cy - s * .2, s * .55), circ(cx + s * .5, cy + s * .06, s * .45), box(cx - s * .55, cy, s * 1.05, s * .51)]
    b = s * .34
    pencil, tip, lead = box(px - s * .8, py - b, s * 1.15, b * 2), poly([(px + s * .35, py - b), (px + s * .95, py), (px + s * .35, py + b)]), poly([(px + s * .75, py - b / 3), (px + s * .95, py), (px + s * .75, py + b / 3)])
    eyes, mouths = [], []
    for x, y, k in ((sx, sy, s * .2), (cx - s * .02, cy + s * .04, s * .2), (px - s * .25, py - s * .05, s * .17)):
        eyes += [circ(x - k, y - k * .3, k * .2), circ(x + k, y - k * .3, k * .2)]
        mouths.append(f"M {x - k * .75:.1f} {y + k * .45:.1f} C {x - k * .4:.1f} {y + k * 1.2:.1f} {x + k * .4:.1f} {y + k * 1.2:.1f} {x + k * .75:.1f} {y + k * .45:.1f}")
    return [(rays, "accent3", None, 0), (circ(sx, sy, s * .66), "accent3", None, 0), *((c, "accent2", None, 0) for c in cloud), (box(px - s * .98, py - b, s * .18, b * 2), "accent2", None, 0), (pencil, "accent1", None, 0), (tip, "bg2", None, 0), (lead, "tx1", None, 0),
            (" ".join(eyes), "tx1", None, 0), (" ".join(mouths), None, "tx1", max(s / 40, 1.5))]


def anor(w, h):
    """Pomegranates among leaves, one of them open."""
    wide = w > h
    u, v = (w, h) if wide else (h, w)
    n = max(round(u / (v * 1.15)), 1)
    r, leaves, fruit, crown, cut, seeds, shine = min(v * .25, u / n * .3), [], [], [], [], [], []
    for i in range(n):
        a, b = u * (i + .5) / n, v * (.5 + (.05 if i % 2 else -.05) * (n > 1))
        x, y = (a, b) if wide else (b, a)
        for k in range(8):
            t = math.pi / 4 * k + .35 + i
            size = min(r * 1.05, v * .45 - r * .62)
            leaves.append(leaf(x + r * .62 * math.cos(t), y + r * .62 * math.sin(t), t, size))
        fruit.append(circ(x, y, r))
        c = r * .34
        crown.append(poly([(x - c * .7, y - r * .9), (x - c, y - r * 1.4), (x - c * .4, y - r * 1.16), (x, y - r * 1.46), (x + c * .4, y - r * 1.16), (x + c, y - r * 1.4), (x + c * .7, y - r * .9)]))
        if i % 2 == 0:
            cut.append(circ(x + r * .12, y + r * .1, r * .62))
            seeds += [circ(x + r * .12 + r * q * math.cos(z), y + r * .1 + r * q * math.sin(z), r * .115) for q, m in ((.44, 9), (.2, 4)) for z in (2 * math.pi * j / m for j in range(m))]
        else:
            shine.append(circ(x - r * .4, y - r * .35, r * .14))
    return [(" ".join(leaves[::2]), "accent2", None, 0), (" ".join(leaves[1::2]), "accent6", None, 0), (" ".join(crown), "accent1", None, 0), (" ".join(fruit), "accent1", None, 0), (" ".join(cut), "bg2", None, 0), (" ".join(seeds), "accent1", None, 0),
            *([(" ".join(shine), "accent3", None, 0)] if shine else [])]
