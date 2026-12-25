"""Petticoat, pleated gown, alternating brocade gores and tucked overskirt.
All embroidery follows the same draped parametric surface as its ground."""


def spray(g, point, x, y, r, k, alt):
    # A flowering stem with two pairs of double-curved leaves.
    def P(u, v):
        return point(x + r * u, y + r * v)

    def vine(init):
        sweep(g, [P(*q) for q in init], r * 0.034, k, sections=4)

    vine([(0.0, 0.02), (0.02, 0.39), (0.0, 0.91), (-0.02, 1.41)])
    for s in (-1, 1):
        vine(
            [
                (0, 0.14),
                (s * 0.15, 0.33),
                (s * 0.355, 0.393),
                (s * 0.56, 0.397),
                (s * 0.715, 0.33),
            ]
        )
        for h, w in ((0.43, 0.94), (0.82, 0.59)):
            g.panel(
                [
                    [P(s * w * (u + 0.12), h + v * w) for u, v in row]
                    for row in [
                        [(0.0, -0.08), (0.026, -0.04)],
                        [(0.21, 0.015), (0.127, 0.27)],
                        [(0.348, 0.26), (0.23, 0.37)],
                        [(0.43, 0.58), (0.427, 0.58)],
                    ]
                ],
                k,
            )
    g.panel(
        [[P(-w, t), P(w, t)] for w, t in [(0.002, 1.0), (0.139, 1.39), (0.002, 1.82)]],
        alt,
    )
    for s in (-1, 1):
        g.panel(
            [
                [P(s * 0.745 - w, t), P(s * 0.745 + w, t)]
                for w, t in [(0.008, 0.163), (0.115, 0.3), (0.008, 0.47)]
            ],
            alt,
        )


def robe():
    g = Garment("Robe", hemSkin)
    rows = smooth(
        [
            (55, 333, 282, -28),
            (131, 317, 255, -25),
            (235, 291, 234, -23),
            (350, 252, 205, -21),
            (490, 202, 171, -15),
            (635, 153, 122, -14),
            (705, 121, 93, -11),
            (744, 97, 71, -7),
            (770, 85, 62, -5),
        ]
    )

    def S(a, y, d=0):
        # Long irregular fluted panels. Put each radial layer on the same fold path.
        x, z, m = rows(y)
        q = max(0.0, (762 - y) / 650)
        b = a + 0.02 * sin(4 * a + 5 * q) + 0.018 * sin(9 * a - 2 * q)
        wave = q**0.67 * (
            9.73 * sin(19 * b + 0.55 * cos(4 * b))
            + 3.7 * sin(29 * b + 1.7)
            + 3.7 * sin(12 * b + q)
            + 4.5 * sin(7 * b - 1.72)
        )
        small = (0.38 + 0.8 * q) * sin(47 * b - q)
        bump = (wave + small * 1.36) * (0.76 + 0.31 * cos(2 * a))
        d = d * (0.35 + 0.65 * min(1, q * 4.1)) + bump
        return vec(
            (
                (x + d) * sin(a),
                y + q**1.95 * (3.1 * sin(17 * b) + 2 * cos(8 * a)),
                m + (z + d) * cos(a),
            )
        )

    def radial(a):
        return vec((sin(a), 0, cos(a)))

    # continuous, ruffled hem with rolled edge and a shadow lining
    aa = ang(420)

    def flounce(a, t):
        y = 96 + t * 110 + 17 * cos(a) + 3.3 * sin(a * 37 + 0.7) * (1 - t)
        return S(
            a,
            y,
            -9
            + 6.25 * cos(63 * a + t * 0.89)
            + 2 * sin(90 * a + t)
            + 1.7 * cos(t * 2 * pi + a * 5),
        )

    sew(g, flounce, aa, L(0, 1, 12), "warm")
    sweep(g, [flounce(a, 0) for a in aa], 1.26, "thread")
    g.panel(
        [
            [flounce(a, t) - radial(a) * d for a in aa]
            for d, t in [(0, 0), (3, 0.01), (6, 0.15), (12, 0.68), (15, 0.86)]
        ],
        "shadow",
    )
    # Underskirt and gathered hem. The silhouette carries the fabric volume.
    bb = ang(292)
    sew(g, S, bb, L(148, 767, 46), "ivory")
    for h, r, k in [(148, 1.55, "thread"), (153, 1.0, "piping"), (160, 1.0, "piping")]:
        sweep(g, [S(a, h, 0.78) for a in aa], r, k, sections=5)
    for base in [0, pi]:
        for off in range(-4, 5):
            a = base + off * 0.1475
            spray(
                g,
                lambda x, y: S(a + x / 309, y, 1.35),
                0,
                157,
                22.1,
                "thread",
                "piping",
            )
            if abs(off) < 4:
                motif(
                    g,
                    lambda x, y: S(a + 0.074 + x / 309, y, 1.55),
                    0,
                    173,
                    6.2,
                    "thread",
                    6,
                )
    for s in [-1, 1]:
        # Velvet side insets bordered in double gold couching.
        def coat(a, y, d=0):
            t = (y - 141) / 622
            return S(s * (a + t * (0.076 * cos(a))), y, 7.6 + d)

        arcA = L(0.55, pi - 0.59, 110)
        hh = L(148, 762, 43)
        sew(g, coat, arcA, hh, "mourning", reverse=s < 0)
        for h, r, k in [
            (148, 1.44, "cocoa"),
            (149, 1.6, "piping"),
            (156, 0.78, "thread"),
        ]:
            sweep(g, [coat(a, h, 1) for a in arcA], r, k)
        for a in (0.552, pi - 0.59):
            for ofs, r, k in [(0, 1.77, "cocoa"), (0.031, 1.06, "piping")]:
                sweep(g, [coat(a + (ofs if a < 1 else -ofs), y, 1.0) for y in hh], r, k)
        for j, a in enumerate(L(0.765, pi - 0.775, 7)):
            proj = lambda x, y: coat(a + x / 317, y, 2.1)
            motif(g, proj, 0, 216 + 6 * cos(j * pi), 19, "thread")
            spray(g, proj, 0, 155, 18.5, "piping", "thread")
            for sign in (-1, 1):
                sweep(
                    g,
                    [
                        proj(v * sign * 41, 168 + 12 * sin(v * pi * 1.25))
                        for v in L(0, 1, 11)
                    ],
                    0.89,
                    "thread",
                    sections=4,
                )

        # Lifted ivory overdress. Cascades to the sides from two rosettes.
        def D(u, t, d=0):
            bottom = (
                485
                - 195 * sin(pi * max(0.0, min(1.0, u))) ** 0.84
                + 24 * sin(6 * pi * u + 1.03)
                + 14 * sin(10 * pi * u)
            )
            a = 0.665 + (pi - 1.33) * u + (0.124 * t - 0.05 * sin(pi * t)) * cos(pi * u)
            y = bottom * (1 - t) + t * 762
            a += 0.034 * sin(u * 6 * pi) * sin(t * pi * 1.47)
            pleat = (1 - t) ** 1.7 * (
                13 * sin(8 * pi * u + 0.62)
                + 6 * cos(14 * pi * u)
                + 5.9 * cos(2 * pi * u)
            )
            h = max(10, 17 + pleat + 8 * (1 - t))
            return S(s * a, y, h + d)

        uu = L(0, 1, 107)
        tt = L(0, 1, 41)
        sew(g, D, uu, tt, "silk", reverse=s < 0)
        g.panel(
            [
                [D(u, t, d) for u in uu]
                for t, d in [(0.0, 0.1), (0, -2.0), (0.055, -6.0), (0.19, -12)]
            ],
            "oxide",
        )
        for t, r, k in [
            (0, 1.64, "thread"),
            (0.016, 1.1, "piping"),
            (0.047, 0.93, "thread"),
        ]:
            sweep(g, [D(u, t, 0.62) for u in uu], r, k, sections=5)
        for u in L(0.064, 0.936, 19):
            spray(
                g,
                lambda x, y: D(u + x / 450, 0.04 + y / 422, 2.62),
                0,
                0,
                10.7,
                "piping",
                "thread",
            )
        for end in (0, 1):
            a0 = 0.665 if not end else pi - 0.665

            def strap(a, t):
                # Draw the binding directly on this side of the curved hem
                u = end + a / 1.81
                return D(u, t, 3.1)

            uv = L(-0.083, 0.083, 9)
            sew(g, strap, uv, tt, "cacao")
            for a in (uv[0], uv[-1]):
                sweep(g, [strap(a, t) for t in tt], 1, "thread")
            c = D(end, 0.03, 14)
            n = unit(radial(s * a0) + (0, 0.185, 0))
            bow(g, c + n * 8, n, 38, 0.116 * s * (1 - 2 * end), True, 1.02)
            flower(g, c + n * 16, n, 30, True, 0.23)
            tassel(g, c + n * 24 - (0, 14, 0), 47, 14, "sun", 0.19 * s)

    # Saffron sash on the wearer's left. Two overlaid ends with slant-cut hems.
    def hang(i, x, t, d=0):
        a = (
            (0.276 + 0.072 * t + x * (0.191 - 0.07 * t))
            if i == 0
            else (0.285 + 0.057 * t + x * (0.20 - 0.031 * t))
        )
        y0 = (162 + 32 * x) if i == 0 else (384 - 42 * x + 13 * x * x)
        y = y0 + (766 - y0) * t
        return S(a, y, (9.5 + 12 * i + d + 3.1 * cos(x * 6 + t * 4) * (1 - t)))

    for i in (0, 1):
        xx = L(-1, 1, 30)
        sew(
            g,
            lambda x, t: hang(i, x, t),
            xx,
            L(0, 1, 44),
            "tangerine" if i == 0 else "sun",
        )
        for x in (-1, 1):
            sweep(g, [hang(i, x, t, 0.2) for t in L(0, 1, 51)], 1.37, "lining")
        for t in (0, 0.023):
            sweep(g, [hang(i, x, t, 1.0) for x in xx], 1.37, "honey")
        for x in (-0.65, 0, 0.65):
            spray(
                g,
                lambda a, b: hang(i, x + a / 51, 0.026 + b / (600 - 210 * i), 1.6),
                0,
                0,
                13.0,
                "peach",
                "honey",
            )
    g.finish()


robe()
