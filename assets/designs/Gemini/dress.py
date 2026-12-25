"""Fitted bodice, folded star skirt, open two-tone asymmetrical overcoat."""


def line_trim(g, points, tone="gold", rad=1.0, rig=None):
    sweep(g, points, rad, tone, rig)


def corsage():
    g = Garment("Equinox")

    # High collar with curved face, rolled double edge, free shoulders.
    def collar(a, y, o=0):
        return vec(
            [
                (32 + o) * sin(a),
                y - (1 - abs(sin(a))) ** 2 * 7.5 * ramp(1022, 990, y),
                -36 + (34 + o) * cos(a),
            ]
        )

    for y1, y2, o, k in [
        (1020, 991, 1, "night"),
        (1021, 1018, 1.5, "ink"),
        (1018, 1015, 1.4, "shade"),
        (993, 990, 2, "deep"),
    ]:
        g.panel([[collar(a, y, o) for a in ang(64)] for y in L(y1, y2, 6)], k, "Chest")
    for y in [1016, 992]:
        line_trim(
            g, [collar(a, y, 2) for a in ang(64)], "lilac" if y > 1000 else "gold", 0.84
        )
    sf = smooth(
        [
            [798, 78, 59, -55],
            [818, 77, 60, -56],
            [842, 79, 61, -61],
            [868, 85, 64, -70],
            [896, 91, 71, -77],
            [910, 92, 70, -79],
            [926, 91, 62, -82],
            [942, 88, 48, -83],
            [957, 89, 30, -80],
            [971, 89, 17, -80],
        ]
    )

    def bust(a, y, d=0):
        w, f, b = sf(y)
        ca, sa = cos(a), sin(a)
        r = 1 / (abs(sa) ** 2.45 + abs(ca) ** 2.45) ** (1 / 2.45)
        off = 5.3 * np.exp(-(((y - 907) / 49) ** 2) - ((abs(a) - 0.53) / 0.302) ** 2)
        return vec(
            [(w + d) * sa * r, y, (f + b) * 0.5 + ((f - b) * 0.5 + d) * ca * r + off]
        )

    def lo(a):
        return 846 - 42 * ramp(0, 1.18, abs(a)) + 9 * ramp(1.52, pi, abs(a))

    def hi(a):
        return (
            925
            + 21 * ramp(0, 0.67, abs(a))
            - 18 * ramp(0.7, 1.6, abs(a))
            + 10 * ramp(1.65, 3.14, abs(a))
        )

    def shell(a, v, h=0):
        return bust(a, hi(a) * (1 - v) + lo(a) * v, h)

    us = ang(112)
    for v0, v1, d, k in [
        (0, 0.074, 0, "silk"),
        (0.074, 0.116, 0, "lilac"),
        (0.116, 0.72, 0, "night"),
        (0.72, 0.756, 0, "violet"),
        (0.756, 0.966, 0, "nova"),
        (0.966, 1, 0, "shade"),
    ]:
        sew(
            g,
            lambda a, v: shell(a, v, d),
            us,
            L(v0, v1, 1 + max(2, int(36 * (v1 - v0)))),
            k,
        )
    for v in [0, 0.106, 0.724, 0.985]:
        line_trim(
            g,
            [shell(a, v, 0.5) for a in us],
            "gold" if v in [0.106, 0.724] else "ink",
            1.0,
        )
    for v in [0, 1]:
        g.panel([[shell(a, v, h) for a in us] for h in (0, -2, -14)], "deep")
    for s in [-1, 1]:
        for a0 in [0.69, 1.25, 2.25]:
            line_trim(
                g,
                [
                    shell(s * (a0 - 0.22 * sin(v * pi)), v, 0.66)
                    for v in L(0.12, 0.724, 25)
                ],
                "seam",
                0.73,
            )
        # Two straps, each a single guided spline over the collarbones
        pts, t = arc(
            [
                [s * 13, 991, 1],
                [s * 32, 981, 14],
                [s * 51, 963, 30],
                [s * 67, 948, 34],
                [s * 75, 938, 33],
            ],
            29,
        )
        seat = unit(np.cross((0, 0.4, 1), t))
        g.panel(pts[:, None] + seat[:, None] * L(-9, 9, 5)[None, :, None], "night")
        for dx in [-8, 8]:
            line_trim(g, pts + seat * dx, "violet", 1)
        # Anchored gold ridges between the choker and rolled edges
        line_trim(
            g,
            [pts[0] + seat[0] * a + vec([0, 0.41, 0.63]) for a in L(-8.95, 8.95, 13)],
            "gold",
            1.46,
        )
        line_trim(
            g,
            [pts[2] + seat[2] * a + vec([0, 0.4, 0.59]) for a in L(-8.95, 8.95, 13)],
            "gold",
            0.74,
        )
        # Rolled outer halter bands
        g.path(
            [
                (s * 27, 1008, -34, 6, 5),
                (s * 59, 1008, -32, 8, 4),
                (s * 80, 997, -10, 10, 4),
                (s * 83, 971, 7, 10, 4),
                (s * 73, 940, 35, 11, 4),
            ],
            "Cl_indigo",
            steps=34,
            res=12,
            guide=(0.55 * s, 0.1, 0.9),
        )
        for j in range(3):
            a = s * (0.71 + j * 0.358)
            p = shell(a, 0.853, 2.0)
            g.emblem(p, [sin(a), 0, cos(a)], 3.7 - j * 0.43, 1.1, "pearl", 0.04, 4)
        line_trim(
            g,
            [shell(s * (0.06 + v * 0.63), 0.702 - 0.187 * v, 1.3) for v in L(0, 1, 17)],
            "bluebell",
            0.71,
        )
    # Necklace and crystal end caps
    bead(g, [0, 993, 3.8], [0, 0, 1], 10, 10, 4, "gold")
    bead(g, [0, 993, 6.4], [0, 0, 1], 7.9, 7.9, 4, "night")
    cord(g, [[0, 991, 6], [0, 983, 17], [0, 955, 43]], 1.25, "gold")
    flare(g, [0, 962, 42], [0, 0.49, 1], 20, tilt=-0.04)
    bead(g, [0, 921, 70], [0, 0.42, 1], 6, 6, 4, "champagne")
    flare(g, [0, 862, 73], [0, -0.12, 1], 19, tilt=0.025)
    g.finish()


corsage()


# Rolled side pleats. The opaque navy underskirt is closed all round.
def kilt():
    g = Garment("Polaris", hemSkin)
    # Closed, fitted dark lining below the open train, two leg rings and waistband.
    inner = Garment("Inner", "Hips")
    rings(
        inner,
        [
            [713, 107, -19, 77],
            [668, 123, -19, 87],
            [627, 127, -18, 84],
            [587, 120, -13, 75],
        ],
        "deep",
        "Hips",
    )
    for s in [-1, 1]:
        inner.panel(
            [
                [[s * (61 + 65 * sin(a)), y, -14 + 68 * cos(a)] for a in ang(48)]
                for y in [627, 581, 559]
            ],
            "deep",
            leg(s),
        )
    inner.finish()
    sf = smooth(
        [
            [454, 223, 168],
            [527, 179, 127],
            [563, 165, 124],
            [614, 148, 111],
            [654, 141, 103],
            [696, 120, 85],
            [727, 110, 79],
            [761, 95, 71],
            [790, 87, 65],
        ]
    )

    def pt(a, y, h=0):
        w, b = sf(y)
        r = ramp(708, 528, y)
        q = 0.81 * cos(18 * a + 0.35 * r) + 0.24 * cos(36 * a + 0.7 * r)
        return (
            vec([(w + h) * sin(a), y, -18 + (b + h) * cos(a)])
            + vec([sin(a), -0.21, cos(a)]) * q * r * 9.01
        )

    def edge(a):
        return (
            520
            + 8 * ramp(2.38, 2.95, abs(a))
            - 7 * sin(3 * a + 0.83)
            - 6 * cos(9 * a)
            - 4 * cos(18 * a + 0.32)
        )

    def top(a):
        return 747 - 40 * np.exp(-abs(a) * 2.48) + 8 * sin(a - 0.33)

    def skirt(a, v, d=0):
        return pt(a, (1 - v) * top(a) + v * edge(a), d)

    aa = ang(216)
    sew(g, skirt, aa, L(0.0, 1, 23), "indigo")
    for v0, v1, mat in [
        (0.858, 0.876, "seam"),
        (0.913, 0.935, "lilac"),
        (0.936, 0.952, "platinum"),
        (0.952, 1, "night"),
    ]:
        sew(g, lambda a, v: skirt(a, v, 1.1), aa, L(v0, v1, 4), mat)

    # Contrasting white insert and gathered underskirt
    def liner(a, v, h=0):
        e = a * 35 + v * 0.86
        return pt(
            a,
            edge(a) + 17 - 39 * v + 2.6 * sin(e),
            -7 + 10 * v + v * (7 * cos(e) + 2.65 * sin(e * 2)) + h,
        )

    for r0, r1, k in [(0, 0.87, "silk"), (0.87, 0.937, "lilac"), (0.937, 1, "snow")]:
        sew(g, liner, ang(350), L(r0, r1, 6), k)
    line_trim(g, [liner(a, 1) for a in ang(400)], "seam", 0.85)

    def inset(a, v, h=0):
        k = 1 - v
        return pt(
            a + 0.094 * k,
            top(a + 0.094 * k) * k + (edge(a) + 24 + 22 * sin(a * 2)) * v,
            2.7 + v * (7 + 6 * cos(a * 23)) * ramp(0.205, 0.43, v) + h,
        )

    for r0, r1, k in [(0, 0.92, "silk"), (0.92, 0.952, "pearl"), (0.952, 1, "lilac")]:
        sew(g, inset, L(0.26, 0.993, 81), L(r0, r1, 1 + max(2, int((r1 - r0) * 21))), k)
    for a in [0.26, 0.993]:
        line_trim(g, [inset(a, v) for v in L(0.0, 1, 29)], "champagne", 1.4)
    for a in [-1.42, -1.07, -0.725, -0.372, -0.034, 0.31, 0.68, 1.025, 1.368]:
        line_trim(
            g, [skirt(a - 0.02 * v, v, 1.3) for v in L(0.21, 0.9, 20)], "seam", 0.62
        )

    # Front belt rises around the hips and clips back to the skin
    def band(a, v, h=0):
        return pt(a, top(a) - 54 * v, 6 + 2 * sin(v * pi) + h)

    for r0, r1, k in [
        (0, 0.14, "deep"),
        (0.14, 0.74, "night"),
        (0.74, 0.942, "indigo"),
        (0.942, 1, "deep"),
    ]:
        sew(g, band, aa, L(r0, r1, 7), k)
    for t in [0, 1]:
        line_trim(g, [band(a, t, 0.58) for a in aa], "gold" if t < 1 else "seam", 1.23)
    g.panel([[band(a, 0, h) for a in aa] for h in [0, -8, -23]], "ink")
    for s in [-1, 1]:
        for j in range(5):
            a = s * (0.25 + j * 0.166)
            p = band(a, 0.24, 1)
            g.emblem(
                p,
                [sin(a), 0, cos(a)],
                3.43 if not j % 2 else 1.73,
                0.91,
                "champagne",
                0,
                4,
            )
        a = s * 1.04
        flare(g, band(a, 0.39, 6), [sin(a), 0, cos(a)], 15, tilt=-s * 0.176)

        def link(t):
            a = s * t * 1.015
            return pt(a, 633 + 76 * t * t, 19 - 6.5 * t)

        line_trim(g, [link(t) for t in L(0, 1, 52)], "bronze", 1.3)
        for t in L(0.03, 1, 26):
            p = link(t)
            bead(g, p, [sin(t * s), 0, cos(t)], 1.62, 1.78, 1.75, "champagne", N=7)
    flare(g, band(0, 0.17, 5), [0, 0, 1], 20, tilt=0.012)
    flare(g, inset(0.792, 0.611, 5), [0.61, 0, 0.79], 27, tilt=-0.13)
    g.finish()


kilt()


# Forked tails: two distinct linings behind the open front. A gap on the spine leaves space for the tail.
def train(s):
    g = Garment("Astrail" + side(s), hemSkin)

    def wing(a, v, d=0):
        angle = 0.929 + a * 1.66 + 0.09 * sin(v * 3.2)
        c = cos(angle)
        u = sin(angle)
        e = ramp(0, 0.64, v)
        w = 118 + 162 * v + 17 * sin(3.8 * v)
        w += e * (8 * cos(a * pi * 6 + v * 3) - 18 * cos(a * 2 * pi))
        r = 91 + 67 * v + 15 * sin(3.1 * v) + 12 * e * sin(a * 5 * pi + v)
        h = 710 - 23 * a - 15 * abs(sin(a * 2 * pi)) + s * 6
        hem = (
            385
            + 99 * sin(pi * a) ** 2
            + 37 * sin(3 * pi * a)
            + 74 * a
            - 15 * s * cos(pi * a)
        )
        return vec(
            [
                s * (w + d) * u,
                h * (1 - v) + hem * v,
                -16 + (r + d) * c + 35 * e * sin(2 * pi * a),
            ]
        )

    for u, v, m in [
        (0, 0.37, "shade"),
        (0.37, 0.84, "bluebell"),
        (0.84, 0.967, "gem"),
        (0.967, 1, "lilac"),
    ]:
        sew(g, wing, L(0.0, 1, 69), L(u, v, max(4, int(50 * (v - u)))), m)
    for u in [0, 1]:
        line_trim(g, [wing(u, t, 1.0) for t in L(0, 1, 50)], "ink", 2.3)
        line_trim(
            g,
            [wing(u + 0.015 * (1 - u * 2), t, 1.0) for t in L(0, 1, 50)],
            "champagne",
            0.79,
        )
    for v, clr in [(0.96, "champagne"), (1.0, "night")]:
        line_trim(g, [wing(u, v, 0.7) for u in L(0, 1, 93)], clr, 1.34)
    for u, v, r in [
        (0.13, 0.84, 16),
        (0.33, 0.71, 8),
        (0.49, 0.76, 4),
        (0.84, 0.89, 12),
        (0.05, 0.764, 6),
        (0.24, 0.58, 4),
    ]:
        flare(
            g,
            wing(u, v, 3),
            [s * sin(0.95 + u * 1.98), 0, cos(0.95 + u * 1.98)],
            r,
            tilt=s * 0.04,
        )

    def pennant(a, v, d=0):
        q = wing(0, v)
        x = q[0] + s * (
            (6 + 10 * v * 0.7) + 17 * sin(v * pi) + a * (8 + 17 * sin(v * pi))
        )
        y = q[1] - 23 * v + abs(a) * 35 * v**2
        z = q[2] + 17 + 19 * sin(v * pi) - a * (10 + 19 * sin(v * pi)) + d
        return vec([x, y, z])

    sew(g, pennant, L(-1, 1, 14), L(0, 1, 48), "night")
    for u in [-1, 1]:
        line_trim(g, [pennant(u, v) for v in L(0, 1, 38)], "seam", 1.69)
        line_trim(
            g, [pennant(u * 0.85, v, 0.56) for v in L(0, 0.982, 37)], "lilac", 0.94
        )
    for v in [0.18, 0.3, 0.397, 0.52, 0.625, 0.771]:
        a = 0.33 * cos(v * 54)
        flare(
            g,
            pennant(a, v, 3),
            [s * 0.66, 0, 0.75],
            4.38 + 2.78 * sin(45 * v),
            tilt=0.1,
        )
    p = pennant(0, 1)
    for i, dy in enumerate([0, 11, 19]):
        bead(g, p - [0, dy, 0], [0, 0, 1], 5 - i, 6 - i, 5 - i, "gold")
    flare(g, p - [0, 39, 0], [s * 0.29, 0, 0.98], 24, tilt=0.16 * s)
    flare(
        g,
        p - [0, 39, 0] - vec([s * 0.29, 0, 0.98]) * 1.86,
        [-s * 0.29, 0, -0.98],
        24,
        tilt=-0.16 * s,
    )
    g.finish()


for s in [-1, 1]:
    train(s)
