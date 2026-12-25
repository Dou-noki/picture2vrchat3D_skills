"""Bishop's sleeves, over-shoulder capelet, scalloped cuffs and alternating corset laces."""


def bishop(s):
    sections = smooth(
        [
            (54, 9, 14, 0),
            (77, 31, 43, 0),
            (98, 38, 48, 0),
            (119, 45, 47, 1),
            (138, 43, 44, 2),
            (159, 45, 46, 1),
            (199, 52, 54, 0),
            (230, 57, 54, -3),
            (247, 57, 54, -6),
            (263, 52, 47, -3),
            (274, 38, 36, 0),
            (278, 32, 31, 0),
            (282, 37, 34, 0),
            (291, 36, 32, 0),
            (300, 32, 30, 0),
            (326, 32, 29, 0),
            (379, 28, 25, 0),
            (421, 23, 22, 0),
            (442, 26, 22, 0),
            (458, 19, 19, 0),
        ]
    )

    def fit(p):
        x = abs(p[0])
        if x < 106:
            return joint("Chest", "UpperArm." + side(s), ramp(54.0, 106.0, x))
        if s < 0 and x > 384:
            return joint("LowerArm.R", "Hand.R", 0.55 * ramp(384, 439, x))
        return limb(s)(p)

    g = Garment("Bishop_" + side(s), fit)

    def S(a, x, d=0):
        r, z, m = sections(x)
        lift = ramp(368, 255, x) * ramp(114, 180, x)
        ease = ramp(0.16, -0.96, sin(a))
        pleat = (
            1.74 * sin(8 * a + x * 0.023)
            + 1.63 * cos(13 * a + x * 0.015)
            + 1.02 * sin(5 * a + x * 0.09)
        )
        h = (
            lift
            * (
                pleat * (1.0 + 0.58 * ramp(231, 259, x))
                - ease * (14 + 8 * ramp(223, 270, x))
            )
            + d
        )
        h += (
            (0.86 * sin(7 * a + x * 0.012) + 1.16 * sin(13 * a + x * 0.01))
            * ramp(281, 307, x)
            * ramp(433, 382, x)
        )
        h += 1.15 * sin(x * 0.177 + a * 4) * ramp(380, 405, x) * ramp(436, 415, x)
        return vec(
            (
                s * (x + lift * 3 * sin(a * 3)),
                977 + m + (r + h) * sin(a),
                -37.8 + (z + h) * cos(a),
            )
        )

    aa = ang(72)
    sew(g, S, aa, L(54, 450, 88), "silk", reverse=s < 0)

    # Bell of ivory over the upper sleeve
    def bell(a, t, d=0):
        x = 68 + (91 + 5.9 * cos(a * 4) + 5 * sin(a)) * t
        return S(a, x, 3.7 + t**1.67 * (15.8 + 3 * cos(5 * a) + 1.8 * sin(12 * a)) + d)

    sew(g, bell, aa, L(0, 1, 24), "light", reverse=s < 0)
    g.panel(
        [
            [bell(a, t, d) for a in aa]
            for t, d in [(1, 0), (0.997, -2), (0.96, -11), (0.92, -17)]
        ],
        "shadow",
    )
    for t, k, r in [(1, "thread", 1.25), (0.942, "piping", 1), (0.72, "piping", 0.68)]:
        sweep(g, [bell(a, t, 0.6) for a in aa], r, k)
    for a in L(-0.34, pi + 0.4, 9):
        spray(
            g,
            lambda x, y: bell(a + x / 56, 0.91 - y / 94, 1.37),
            0,
            0,
            10.45,
            "thread",
            "piping",
        )

    # gathered binding and wrist frill
    def edge(a, t, d=0):
        x = 426 + (34 if s > 0 else 21) * t + 1.9 * sin(8 * a) * t
        r = 25 + t * (10.6 if s > 0 else 7.4) + (0.5 + 4.65 * t) * cos(16 * a + t)
        if s < 0:
            x -= t * 7 * ramp(0.4, -0.68, sin(a))
        return vec((s * x, 977 + (r + d) * sin(a), -37.8 + (r + d) * cos(a)))

    def band(u, v):
        sew(g, lambda a, x: S(a, x, 2.12), aa, L(u, v, 9), "warm", reverse=s < 0)
        for x in (u + 0.1, u + 3, v - 3, v):
            sweep(
                g,
                [S(a, x, 2.6) for a in aa],
                0.89,
                "thread" if x == v or x < u + 2 else "piping",
            )

    band(279, 297)
    band(411, 430 if s > 0 else 426)
    sew(g, edge, ang(145), L(0, 1, 10), "lace", reverse=s < 0)
    for t in (0.79, 1):
        sweep(
            g,
            [edge(a, t, 0.45) for a in ang(160)],
            0.94,
            "shadow" if t == 1 else "rose",
        )
    g.panel(
        [
            [edge(a, t, d) for a in ang(146)]
            for t, d in [(1, 0.1), (0.95, -1.4), (0.23, -1.5), (0, -7)]
        ],
        "warm",
    )
    # Visible diagonals on the outside of the forearm
    center = 1.016
    for i in [-1, 1]:
        sweep(
            g, [S(center + 0.41 * i, x, 1.12) for x in L(297, 414, 56)], 1.52, "shadow"
        )
        for x in L(301, 411, 6):
            n = vec((0, sin(center + i * 0.33), cos(center + i * 0.33)))
            g.trim(S(center + 0.33 * i, x, 1.5), n, 2.63, 0, 1.0, "!ArtBrass", N=13)
        for j in range(5):
            sweep(
                g,
                [
                    S(
                        center + i * 0.33 * (1 - 2 * t),
                        301 + (j + t) * 22,
                        2.14 + 1.78 * sin(t * pi) + 0.6 * i,
                    )
                    for t in L(0, 1, 15)
                ],
                1.41,
                "leather",
            )
    n = vec((0.146 * s, sin(center), cos(center)))
    flower(g, S(center, 287, 4.7), n, 10.26, False)
    for a in (0.56, 1.53):
        g.pin(S(a, 423, 3), (0, sin(a), cos(a)), 3.24, 2, "!ArtGilt")
    g.finish()


for handed in (1, -1):
    bishop(handed)
