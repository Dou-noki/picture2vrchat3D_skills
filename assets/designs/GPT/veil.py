def vest():
    g = Garment("Arch")
    shape = smooth(
        [
            (647, 118, 90, -12),
            (706, 113, 84, -9),
            (743, 98, 76, -8),
            (795, 82, 66, -2),
            (821, 84, 69, -2),
            (843, 92, 75, -3),
            (883, 101, 88, -1),
            (908, 102, 86, -6),
            (930, 96, 84, -11),
            (944, 86, 79, -17),
            (962, 72, 72, -24),
            (981, 57, 63, -29),
            (999, 42, 50, -32),
            (1013, 35, 41, -36),
        ]
    )

    def F(a, y, h=0):
        u, v, d = shape(y)
        h += 1.8 * ramp(895.0, 947.0, y) * ramp(994.0, 975.0, y)
        h += 0.67 * (sin(16 * a + y * 0.021) + sin(22 * a - y * 0.014))
        return vec(((u + h) * sin(a), y, d + (v + h) * cos(a)))

    aa = ang(119)
    sew(g, F, aa, L(665, 1013, 56), "moon")
    for s in [-1, 1]:
        for offset, hi in [(0.0, "silver"), (0.043, "shell")]:
            sweep(
                g,
                [
                    F(s * (0.76 + 0.45 * (1 - u) + offset), 916 + 77 * u, 2.2)
                    for u in L(0, 1, 44)
                ],
                1.31,
                hi,
            )
        for i in range(6):
            y = 959 - 15 * i
            sweep(
                g,
                [
                    F(s * (0.13 + 0.14 * sin(u * pi)), y + 11 * u, 2.04)
                    for u in L(0, 1, 14)
                ],
                0.78,
                "orchid",
            )
    for s in [-1, 1]:
        sweep(
            g,
            [
                F(s * (0.69 + 1.74 * t), 946 + 4 * cos(2 * pi * t), 1.4)
                for t in L(0, 1, 61)
            ],
            0.83,
            "orchid",
        )
    for y, h, m in [
        (1008, 1.7, "silver"),
        (1012, 0.99, "pearl"),
        (993, 1.8, "!ArtGilt"),
        (990, 0.85, "silver"),
        (703, 1.6, "orchid"),
        (717, 1.4, "!ArtGilt"),
    ]:
        sweep(g, [F(a, y, 1) for a in aa], h, m)
    for s in [-1, 1]:
        for w, k in [(0.49, "orchid"), (0.64, "!ArtGilt"), (0.96, "shell")]:
            sweep(
                g,
                [
                    F(s * w * (1 - 0.39 * sin(2 * pi * (y - 710) / 301)), y, 1)
                    for y in L(702, 990, 48)
                ],
                1.16,
                k,
            )
        for i in range(4):
            y = 960 - 24 * i
            sweep(
                g,
                [F(s * 0.21 * sin(v * pi), y - v * 25, 2.1) for v in L(0, 1, 21)],
                1.72,
                "!ArtBrass",
            )
        for j in range(2):
            sweep(
                g,
                [
                    F(
                        s * (0.46 + 0.84 * t),
                        718 + 57 * t + 18 * j + sin(2 * pi * t) * 5,
                        2,
                    )
                    for t in L(0, 1, 45)
                ],
                1.36,
                "silver" if j == 0 else "shell",
            )
    for i in range(5):
        y = 961 - 25 * i
        z = F(0, y, 3)
        g.emblem(z, (0, 0, 1), 8, 2, "!ArtBrass", num=4)
        bead(g, z + [0, 0, 2], (0, 0, 1), 2.35, 4.37, 2.81, "!ArtSpinel")
    knot(g, F(0, 989, 2), (0, 0.2, 1), 12)
    knot(g, F(0, 855, 2), (0, 0, 1), 9)
    g.finish()


def train():
    g = Garment("Train", "Hips")

    # Narrow fitted skirt flares towards a fluted hem. Offset front opening exposes only the shod lower leg.
    def gown(a, t, d=0):
        fall = t**1.8
        h = 675 + 32 * (1 + cos(a)) * 0.5
        y = (
            711
            - h * t
            + 11 * (1 + sin(7 * a)) * fall
            + 8 * fall * cos(14 * a)
            + 31 * fall * (cos(a) + 1)
        )
        w = 116 + 34 * t + 113 * fall + 6 * sin(pi * t * 2)
        v = 95 + 22 * t + 112 * fall
        f = t**1.1 * (
            6.3 * sin(17 * a + t * 0.7)
            + 4.4 * sin(29 * a - t)
            + 3 * sin(11 * a + t * 0.36)
        )
        return vec(((w + d + f) * sin(a), y, -7 - 34 * fall + (v + f + d) * cos(a)))

    aa = ang(240)
    g.panel([[gown(a, t) for a in aa] for t in L(0, 1, 54)], "dove", flip=True)

    def layer(a, t, b=0):
        deg = -0.32 + 0.52 * t
        v = deg + (2 * pi - 0.72 * t) * a
        q = t * (0.944 + 0.046 * sin(v * 3 + 0.18) + 0.075 * (a**3))
        return gown(v, q, 5.2 + 9 * t + b)

    A = L(0, 1, 228)
    g.panel([[layer(a, t) for a in A] for t in L(0, 1, 64)], "moon", flip=True)
    for t, m, r in [
        (1, "silver", 1.8),
        (0.987, "pearl", 1.22),
        (0.96, "orchid", 1.21),
        (0.937, "shell", 0.95),
    ]:
        sweep(g, [layer(a, t, 0.97) for a in A], r, m)
    for a in [0, 1]:
        for dt in (0, 0.003):
            sweep(
                g,
                [layer(a + dt if not a else a - dt, t, 1) for t in L(0.001, 1, 108)],
                1.29,
                "orchid" if not dt else "silver",
            )
    for a in L(0.025, 0.972, 27):
        q = layer(a, 0.908, 2.4)
        n = unit(q - [0, q[1], -33])
        g.emblem(q, n, 11, 1.22, "orchid", num=4, inner=0.28)
        if 0.01 < a < 0.14 or 0.88 < a < 0.98 or abs(a - 0.53) < 0.095:
            knot(g, layer(a, 0.855, 4), n, 12)

    def pleat(a, t):
        q = layer(a, 1, -1.4)
        return (
            q
            + unit(q - [0, q[1], -34]) * (8 * t + 4 * t * sin(52 * 2 * pi * a))
            - [0, 26 * t + 6 * t * cos(52 * 2 * pi * a), 0]
        )

    aa2 = L(0, 1, 460)
    g.panel([[pleat(a, t) for a in aa2] for t in L(0, 1, 7)], "shell")
    sweep(g, [pleat(a, 1) for a in aa2], 1.23, "silver")
    # folded flying panels curving down the two sides of the dress
    for s in [-1, 1]:

        def flap(a, t, b=0):
            q = gown(
                s * (0.75 + 1.53 * a + 0.19 * t + 0.078 * sin(t * 12 + a * 5)),
                0.91 * t + 0.02,
                12 + 26 * t + b + 11 * t * sin(a * 9 + t * 3),
            )
            return q + [0, 31 * sin(2 * pi * a) * t, 0]

        g.panel(
            [[flap(a, t) for a in L(0, 1, 72)] for t in L(0, 1, 87)], "dove", flip=s > 0
        )
        for a in (0, 1):

            def curl(t, w):
                q = flap(a, t)
                b = sin(pi * t) ** 0.4 * w
                return q + vec(
                    [
                        s * (33 + 18 * sin(22 * t)) * b,
                        -25 * w * t,
                        (1 - 2 * a) * (15 + 21 * cos(22 * t)) * b,
                    ]
                )

            g.panel(
                [[curl(t, w) for w in L(0, 1, 14)] for t in L(0, 1, 122)],
                "moon",
                flip=s < 0,
            )
            sweep(g, [curl(t, 1) for t in L(0, 1, 122)], 1.23, "silver")
        sweep(g, [flap(a, 1, 1.5) for a in L(0, 1, 92)], 1.5, "orchid")
        knot(g, flap(0.215, 0.95, 3.7), (s * 0.92, 0, 0.5), 20)
        knot(g, (s * 86, 708, 59), (0.63 * s, 0.17, 0.98), 26)
        star_drop(g, (85 * s, 682, 92), 38 if s < 0 else 70)
    for j in (0, 1):

        def P(t):
            return (
                89 * t,
                692 - 36 * (1 - t * t) + 6 * t - 18 * j,
                97 - 36 * t * t + 9 * j,
            )

        sweep(g, [P(t) for t in L(-1, 1, 64)], 1.12, "!ArtBrass")
        for t in L(-0.94, 0.94, 24):
            g.pin(P(t), (0, 0, 1), 2.49, 2.59, "!ArtGilt", N=8)
    star_drop(g, (16, 645, 112), 51)
    g.finish()


def veil(s):
    g = Garment("Tulle_" + side(s), limb(s))

    def cuff(a, t, h=0):
        x = 172 + 257 * t
        r = 35 - 14 * t + 1 * sin(9 * a) + h
        return vec([s * x, 977 + r * cos(a), -38 + r * sin(a)])

    aa = ang(76)
    g.panel([[cuff(a, t) for a in aa] for t in L(0, 1, 44)], "dove")
    for t, j in [(0, 1), (1, -1)]:
        g.panel(
            [
                [cuff(a, t + q * j, h) for a in aa]
                for q, h in [(0, 1.0), (-0.003, -1.0), (0.013, -6), (0.018, -14)]
            ],
            "orchid",
        )
        g.panel(
            [
                [cuff(a, t + q * j, h + 1.5 * sin(14 * a)) for a in aa]
                for q, h in [(0.03, 1.1), (0, 4.9), (-0.017, 6), (-0.032, 7.3)]
            ],
            "moon",
        )
        sweep(
            g,
            [cuff(a, t - 0.032 * j, 7.3 + 1.5 * sin(14 * a)) for a in aa],
            0.8,
            "silver",
        )
    for b in (0.173, 0.248):
        sweep(g, [cuff(a, b, 1.8) for a in aa], 1.0, "!ArtGilt")
    for t in (0.064, 0.104, 0.920, 0.946):
        sweep(
            g,
            [cuff(a, t, 1.8) for a in aa],
            2.4,
            "orchid" if t not in (0, 1) else "silver",
        )
    knot(g, cuff(1.47, 0.114, 3), (0, 0, 1), 13)
    for j in [-1, 1]:
        sweep(
            g,
            [
                cuff(1.6 + j * 0.29 * sin((t - 0.214) * pi * 7 / 0.716), t, 2)
                for t in L(0.214, 0.93, 86)
            ],
            1.12,
            "silver",
        )
    for z in L(0.214, 0.93, 8):
        g.pin(cuff(1.6, z, 2.8), (0, 0, 1), 2.0, 1.7, "!ArtGilt", N=10)
    g.finish()


vest()
train()
for s in [-1, 1]:
    veil(s)
