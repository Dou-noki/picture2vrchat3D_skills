"""Gathered linen, silk inset, jabot, double breasted cincher and chatelaine."""


def jacket():
    g = Garment("Chemise")
    shape = smooth(
        [
            (735, 99, 75, -9),
            (757, 93, 69, -6),
            (785, 85, 65, -3),
            (821, 84, 69, -2),
            (834, 91, 73, -2),
            (879, 98, 82, -3),
            (905, 101, 86, -7),
            (925, 101, 82, -11),
            (944, 99, 69, -19),
            (962, 97, 61, -25),
            (981, 91, 54, -31),
            (991, 71, 44, -32),
            (1003, 41, 38, -36),
            (1026, 34, 34, -38),
        ]
    )

    def F(a, y, h=0):
        u, v, d = shape(y)
        p = a + 0.035 * cos(4 * a + y * 0.043)
        h += (
            (
                1.98 * sin(19 * p + 0.037 * y)
                + 1.4 * sin(11 * p + 0.01 * y)
                + 1.0 * sin(33 * p - 0.04 * y)
            )
            * ramp(820, 847, y)
            * ramp(998, 911, y)
        )
        return vec(((u + h) * sin(a), y, d + (v + h) * cos(a)))

    ab = ang(142)
    sew(g, F, ab, L(744, 1013, 45), "silk")

    # shoulder fichu, mitred and gathered into the flower at the throat
    def bib(a, t, d=0):
        b = (1.0 - abs(cos(a))) ** 0.83
        y = 1004 * (1 - t) + (901 + 60 * b - 11 * cos(a)) * t
        return F(a, y, 2.5 + d + 3 * t + 1.6 * t * sin(22 * a))

    sew(g, bib, ab, L(0, 1, 21), "light", reverse=True)
    for t, k, r in [
        (1, "thread", 1.12),
        (0.968, "piping", 0.62),
        (0.887, "shadow", 0.78),
    ]:
        sweep(g, [bib(a, t, 0.78) for a in ab], r, k)

    def lace(a, v):
        p = bib(a, 1, 0)
        return F(
            a, p[1] - v * (12 + 2.4 * cos(a * 34)), 4.7 + v * (3 + 1.7 * cos(a * 68))
        )

    sew(g, lace, ang(408), L(0, 1, 6), "lace", reverse=True)
    sweep(g, [lace(a, 1) for a in ang(335)], 0.79, "shadow", sections=4)

    # double standing ruff
    def collar(a, t, d=0):
        y = 988 + (35 + 1.9 * sin(a * 23)) * t
        r = 43 - 6 * sin(t * pi) + t * t * 1.95 * cos(30 * a) + d
        return vec((sin(a) * r, y, -35 + cos(a) * (r + 0.87)))

    sew(g, collar, ang(207), L(0, 1, 13), "snow")
    for t, k, r in [
        (1, "rose", 1.2),
        (0.64, "warm", 1.0),
        (0.143, "thread", 0.86),
        (0.075, "piping", 0.86),
    ]:
        sweep(g, [collar(a, t, 0.12) for a in ang(192)], r, k)
    # ruffled placket
    for s in (-1, 1):

        def lacefall(u, t):
            y = 917 - 94 * t + 1.9 * sin(u * 5 + t * 49)
            a = s * (0.023 + 0.13 * u * (0.96 - 0.26 * t))
            return F(a, y, 5.0 + 2.1 * u * sin(t * 59 + u * 2))

        sew(g, lacefall, L(0, 1, 7), L(0, 1, 79), "warm")
        sweep(g, [lacefall(1, t) for t in L(0, 1, 97)], 0.91, "shadow")
    for y in [879, 857, 837]:
        g.pin(F(0, y, 7.1), (0, 0, 1), 3.4, 2.6, "!ArtGilt")
    # A narrow lace appliqué on each side of the jabot, following the cut of the capelet.
    for s in (-1, 1):
        for a in (0.423, 0.62, 0.836):
            spray(
                g,
                lambda x, y: bib(s * (a + x / 86), 0.884 - y / 91, 1.73),
                0,
                1,
                8.5,
                "piping",
                "shadow",
            )
    # split silk tab, traced edge and tiny gilded motif.
    for s in [-1, 1]:

        def tab(x, t):
            y = 972 * (1 - t) + (900 + 9 * x - 4 * s) * t
            p = F(
                s * (0.10 + t * 0.12 + x * (0.09 + 0.114 * t)),
                y,
                13.5 + 4 * t + 1.32 * sin(6 * x) + s * 2,
            )
            return p + vec((0, 0, 3.7 * sin(t * pi)))

        sew(g, tab, L(-1, 1, 24), L(0, 1, 33), "deep", reverse=s > 0)
        for x in (-1, 1):
            sweep(g, [tab(x, t) for t in L(0, 1, 27)], 0.68, "ink")
        for t in (0.878, 0.926):
            sweep(g, [tab(x, t) for x in L(-1, 1, 25)], 0.81, "thread")
        motif(
            g,
            lambda x, y: tab(x / 18, 0.75 - y / 77) + (0, 0.68, 1),
            0,
            0,
            6.7,
            "piping",
            8,
        )
    flower(g, F(0, 972, 16), (0, 0.46, 0.89), 25.1, True, 0.013)

    # High waist. Curved dark band and antique buttons.
    def belt(a, t, d=0):
        y = (748 - 15 * cos(2 * a) - 7 * cos(a)) * (1 - t) + (827 + 3 * cos(2 * a)) * t
        return F(a, y, 6.5 - 2 * sin(t * pi) + d)

    sew(g, belt, ab, L(0, 1, 27), "mourning")
    for t, k, r in [
        (0.0, "ink", 2.2),
        (0.059, "thread", 0.72),
        (0.927, "cacao", 1.0),
        (1.0, "ink", 2.2),
    ]:
        sweep(g, [belt(a, t, 1) for a in ab], r, k)
    for s in [-1, 1]:
        for a in [0.694, 1.25, 2.14, 2.84]:
            sweep(g, [belt(a * s, t, 1.1) for t in L(0.055, 0.987, 22)], 0.84, "mocha")
        for t in [0.31, 0.77]:
            a = s * (0.358 + 0.118 * t)
            n = vec((sin(a), 0, cos(a)))
            c = belt(a, t, 1.64)
            g.pin(c, n, 6, 3, "!ArtBrass")
            g.pin(c + n * 2.5, n, 4, 2.3, "!ArtGilt")
            g.pin(c + n * 4.3, n, 1.35, 0.84, "!ArtLight", N=9)
    for i in range(2):

        def chain(t):
            return belt(
                -1.455 + 2.05 * t,
                0.55 - 0.243 * sin(pi * t) - 0.206 * (1 - i) * sin(pi * t * 0.87),
                3.5,
            )

        sweep(g, [chain(t) for t in L(0, 1, 57)], 0.88, "!ArtBrass")
        for j, t in enumerate(L(0, 1, 41)):
            g.pin(
                chain(t),
                unit(chain(t) - (0, 770, -7)),
                1.39,
                1.3,
                "!ArtGilt",
                N=6,
                oval=0.98 + 0.3 * (j % 2),
            )
    c = belt(0.695, 0.387, 8)
    g.trim(c, (0.466, 0, 0.89), 12, 0, 2.5, "!ArtGilt")
    g.pin(c, (0.466, 0, 0.89), 7, 3.4, "!ArtRuby")
    # Drifting trinkets to either side of the sash.
    for j in range(3):
        q = c + (j * 7 - 18, -8 + 4 * j, 8 - j * 2)
        curve = [
            q,
            (46 + 11 * j, 738, 100),
            (44 + 13 * j, 705 + 7 * j, 128),
            (45 + j * 18, 694 + 14 * j, 136),
        ]
        cord(g, curve, 2.34 if j != 1 else 3, "lining" if j != 1 else "velour")
        for p in curve[1:]:
            g.pin(p, (0, 0, 1), 3.74, 3.37, "!ArtGilt", N=9)
        tassel(
            g,
            vec(curve[-1]),
            61 - j * 4,
            7,
            ["sun", "mourning", "sun"][j],
            0.114 + 0.04 * j,
        )
    g.finish()


jacket()
