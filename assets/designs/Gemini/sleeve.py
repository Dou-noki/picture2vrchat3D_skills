"""Silk armlets with fluted linings, bell sleeves and pointed cuffs."""


def sleeves(s):
    k = side(s)
    g = Garment("Sleeve" + k, limb(s))
    a0 = ang(64)

    def at(a, x, y, z, r):
        return vec([s * x, 977 + y + cos(a) * r, -37 + z + sin(a) * r])

    def puff(a, t, h=0):
        x = 167 + 124 * t
        r = (
            31
            + 7.2 * sin(pi * t)
            + 1.84 * cos(a * 6 + sin(t * 6)) * sin(pi * t) ** 2
            + 1.64 * sin(t * 17 + 0.75 * cos(a * 3)) * sin(t * pi)
            + h
        )
        return at(a, x, 0, 0, r - 14 * ramp(0.62, 0.89, t))

    for u, v, k0, h in [
        (0, 0.182, "bluebell", 0.5),
        (0.18, 0.94, "silk", 0),
        (0.93, 0.99, "ink", 1),
    ]:
        sew(g, lambda a, t: puff(a, t, h), a0, L(u, v, 4 + int((v - u) * 23)), k0)
    for u, d0, color in [
        (0, 0.76, "ink"),
        (0.047, 0.96, "lilac"),
        (0.155, 1.0, "gem"),
        (0.19, 0.31, "lilac"),
    ]:
        line_trim(g, [puff(a, u, d0) for a in a0], color, 0.91)
    g.panel([[puff(a, 0, d) for a in a0] for d in (0, -4, -15)], "shade")

    def shell(a, u, h=0):
        # Widen the volume toward the side away from the palm.
        x = (
            258
            + u * 152
            + sin(pi * u) * cos(2 * a + 1.68) * 2.5
            + u**3 * (19 * cos(a + 0.7) + 10 * cos(a * 3))
        )
        r = 39 - 4 * sin(pi * u) + u**2 * 27 + 2.4 * sin(u * 7) * sin(a * 3) + h
        return at(a, x, 2 + u**2 * 8, -(u**2) * 6, r + 2.8 * (1 - ramp(0, 0.27, u)))

    for u, v, c in [
        (0, 0.12, "indigo"),
        (0.12, 0.898, "night"),
        (0.898, 0.927, "lilac"),
        (0.927, 0.989, "bluebell"),
        (0.989, 1, "ink"),
    ]:
        sew(g, shell, a0, L(u, v, 4 + int((v - u) * 31)), c)
    for u in [0, 0.099, 0.91, 1]:
        line_trim(
            g,
            [shell(a, u, 1) for a in a0],
            "gold" if u in [0.099, 0.91] else "deep",
            1.1,
        )
    g.panel([[shell(a, 0, d) for a in a0] for d in (0, -2, -9)], "ink")
    # Lined reverse, white triangular turnback and wrist frill
    for u0, u1, c in [(0.26, 0.89, "nova"), (0.89, 1, "leaf")]:
        sew(g, lambda a, u: shell(a, u, -2), a0, L(u0, u1, 13), c, reverse=True)
    g.panel([[shell(a, 1, d) for a in a0] for d in (0, -0.81, -2.2)], "ink")
    for j in range(3):
        a = j * 2 * pi / 3 + 0.75

        def tip(b, t):
            return shell(a + t * b * 0.56, 0.64 + t * 0.36, 1.1)

        sew(g, tip, L(-1, 1, 12), L(0.002, 1, 17), "lilac" if j else "silk")
        for b in [-1, 1]:
            line_trim(g, [tip(b, u) for u in L(0, 1, 20)], "seam", 0.74)
        for u, o in [(0.526, 0.21), (0.451, -0.22), (0.348, 0.16)]:
            pp = shell(a + o, u, 1.1)
            g.emblem(
                pp,
                [s * -0.15, cos(a + o), sin(a + o)],
                4.7 if u > 0.5 else 2.1,
                1.0,
                "pearl",
                0.04,
                4,
            )
    for a in [-0.46, 1.48]:
        line_trim(
            g,
            [shell(a + 0.18 * sin(u * pi), u, 0.52) for u in L(0.12, 0.89, 26)],
            "seam",
            0.81,
        )

    def cuff(a, u, h=0):
        return at(
            a,
            367 + 58 * u + 1.2 * sin(9 * a) * u**2,
            0,
            0,
            29 - 9 * u + cos(a * 8) * 1.5 + h,
        )

    sew(g, cuff, a0, L(0, 1, 19), "silk")
    sew(g, lambda a, t: cuff(a, t, 1.6), a0, L(0.59, 0.792, 5), "gem")

    def pleat(a, t):
        return at(
            a,
            416 + 13 * t + 2.2 * sin(a * 10) * t,
            0,
            0,
            23 + 9 * t + 4 * cos(a * 10) * t,
        )

    sew(g, pleat, ang(120), L(0, 1, 7), "silk")
    line_trim(g, [pleat(a, 1) for a in ang(120)], "lilac", 1.25)
    # Paired pleated bows on the sides of the arms.
    axis = unit([s * 0.09, 0.68, 0.76])
    ctr = shell(0.876, 0.113, 5)
    for j in [-1, 1]:
        pts = []
        for u in L(0, 1, 19):
            c = ctr + [
                s * (-12 * sin(u * pi) + 15 * u),
                6 + 11 * sin(u * 2 * pi),
                j * 31 * sin(u * pi),
            ]
            pts.append(
                [
                    c + vec([s, -0.02, 0.16]) * (6 + 11 * sin(u * pi)) * v
                    for v in L(-1, 1, 7)
                ]
            )
        g.panel(pts, "indigo")
        line_trim(g, vec(pts)[:, 0, :], "seam", 1.25)
    flare(g, ctr + axis * 14, axis, 14, tilt=-0.3 * s)
    g.finish()


for s in [-1, 1]:
    sleeves(s)
