"""Scalloped leather ankle boots. Separate heel block, arch support and working lacing."""


def boots(s):
    g = Garment("Boot_" + side(s), foot(s))
    curve = smooth(
        [
            (1, 37, 116, -69),
            (10, 38, 117, -70),
            (19, 38, 117, -70),
            (31, 37, 113, -70),
            (42, 36.5, 103, -70),
            (51, 36, 85, -70),
            (60, 35, 63, -69),
            (74, 32, 33, -68),
            (90, 31, 14, -67),
            (108, 30, 3, -66),
            (122, 31, 1, -65),
            (149, 32, 2, -64),
            (166, 31, 3, -67),
            (187, 32, 4, -66),
        ]
    )

    def B(a, y, d=0):
        w, fr, ba = curve(y)
        q = cos(a)
        t = sin(a)
        boost = ramp(0.48, -0.45, q) * 30 * ramp(87, 9, y)
        lift = boost + 6 * ramp(0.66, 0.99, q) * ramp(40, 10, y)
        z = (fr + ba) * 0.5 + q * ((fr - ba) * 0.5 + d)
        w = w * (1 - 0.061 * cos(3 * a) * ramp(71, 28, y))
        return vec((s * (55.4 + (w + d) * t), y + lift, z))

    aa = ang(70)
    for key, rows in [
        ("sole", [(1, -3), (2, 0), (5, 2), (8, 1.7), (10, 1.9)]),
        ("leather", [(8, 1.86), (10, 2.4), (12, 1.5), (14, 0.5)]),
        ("boot", [(11, 0), (17, 0)] + [(y, 0) for y in L(20, 135, 37)]),
    ]:
        g.panel([[B(a, y, d) for a in aa] for y, d in rows], key, flip=s < 0)
    g.panel([[B(a, 1, -3) for a in aa], [(s * 55.4, 3, 36)] * len(aa)], "sole")

    # slightly tapering block heel
    def block(a, y):
        x, z = sin(a), cos(a)
        r = (abs(x) ** 3.6 + abs(z) ** 3.6) ** (-1 / 3.6)
        return vec(
            (s * (55.4 + (7 + y * 0.38) * x * r), y, -44 + z * r * (6 + y * 0.41))
        )

    for start, stop, k in [(0, 4, "sole"), (4, 28, "leather"), (28, 41, "thread")]:
        sew(g, block, aa, [start, stop], k, reverse=s < 0)
    g.panel([[block(a, 0) for a in aa], [(55.4 * s, 0, -44)] * len(aa)], "leather")

    for y in (12, 99, 121, 131):
        sweep(
            g, [B(a, y, 1.24) for a in aa], 1.65, "leather" if y != 121 else "mulberry"
        )
    for i in (1, -1):
        sweep(
            g,
            [B(i * (0.5 + 0.62 * ramp(69, 112, y)), y, 1.4) for y in L(21, 133, 42)],
            0.92,
            "thread",
        )
    knot(g, B(0, 42, 0), (0, 0.62, 0.79), 14)
    star_drop(g, B(1.45, 128, 3), 19)
    g.finish()


for handed in (-1, 1):
    boots(handed)
