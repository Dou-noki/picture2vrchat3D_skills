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
        ("boot", [(11, 0), (17, 0)] + [(y, 0) for y in L(20, 173, 45)]),
    ]:
        g.panel([[B(a, y, d) for a in aa] for y, d in rows], key, flip=s < 0)
    g.panel([[B(a, 1, -3) for a in aa], [(s * 55.4, 3, 36)] * len(aa)], "sole")

    # slightly tapering block heel
    def block(a, y):
        x, z = sin(a), cos(a)
        r = (abs(x) ** 3.6 + abs(z) ** 3.6) ** (-1 / 3.6)
        return vec(
            (s * (55.4 + (19 + y * 0.18) * x * r), y, -44 + z * r * (16 + y * 0.19))
        )

    for start, stop, k in [(0, 4, "sole"), (4, 28, "leather"), (28, 41, "thread")]:
        sew(g, block, aa, [start, stop], k, reverse=s < 0)
    g.panel([[block(a, 0) for a in aa], [(55.4 * s, 0, -44)] * len(aa)], "leather")
    # quarter panel, tongue and raised toe cap
    for i in [1, -1]:
        sweep(
            g,
            [B(i * (0.46 + 0.71 * ramp(64, 123, y)), y, 0.52) for y in L(29, 171, 41)],
            0.75,
            "thread",
        )
    for y, k, d in [
        (12, "thread", 1.0),
        (154, "shadow", 1.0),
        (162, "thread", 0.97),
        (171, "leather", 1.63),
    ]:
        sweep(g, [B(a, y, d) for a in aa], 1, k)
    sew(
        g,
        lambda a, y: B(a, y, 1.65),
        L(-0.342, 0.342, 23),
        L(43, 179, 52),
        "warm",
        reverse=s < 0,
    )
    g.panel(
        [
            [B(a, y, d) for a in aa]
            for y, d in [(165, 1), (170, 2.41), (174, 2.14), (174, -2), (161, -3)]
        ],
        "warm",
    )
    for sign in (-1, 1):
        sweep(g, [B(0.347 * sign, y, 1.86) for y in L(44, 179, 59)], 1.37, "leather")
        for y in [46, 55, 66, 82, 101, 122, 143, 164]:
            g.trim(
                B(0.35 * sign, y, 2.22),
                unit((0.32 * s * sign, ramp(97, 52, y), 0.8)),
                2.26,
                0.05,
                1.14,
                "!ArtBrass",
                N=10,
            )
        for y, h in zip(
            [46, 55, 66, 82, 101, 122, 143], [55, 66, 82, 101, 122, 143, 164]
        ):
            sweep(
                g,
                [
                    B(
                        0.35 * sign * (1 - 2 * t),
                        y + (h - y) * t,
                        3 + sin(pi * t) * (1.83 + 1.18 * sign),
                    )
                    for t in L(0, 1, 13)
                ],
                1.37,
                "leather",
            )
    for a in [-1.67, 1.67]:
        motif(g, lambda x, y: B(a + x / 32, 124 + y, 1.18), 0, 0, 12, "thread")
    for j in [-1, 1]:
        cord(
            g,
            [
                B(0, 167, 4),
                B(0.309 * j, 177, 5),
                B(0.57 * j, 166, 5),
                B(0, 167, 4),
                B(0.52 * j, 148, 7),
                B(0.76 * j, 127, 7),
            ],
            1.31,
            "leather",
        )
    g.pin(B(0, 167, 6), (0, 0, 1), 3.7, 2.65, "!ArtGilt")
    g.finish()


for handed in (-1, 1):
    boots(handed)
