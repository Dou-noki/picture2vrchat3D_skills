def regalia():
    g = Garment("Boreal", "Head")
    swatch(dict(petal="f0c6d5", ivory="ffe3e5"))
    for s in [-1, 1]:
        # taper with a helical rib, shade on underside
        c, t = arc(
            [
                (58 * s, 1167, -32, 22),
                (81 * s, 1200, -37, 27),
                (84 * s, 1239, -42, 21),
                (71 * s, 1272, -48, 14),
                (75 * s, 1297, -53, 6),
                (89 * s, 1311, -55, 0.21),
            ],
            163,
        )
        u = unit(np.cross((0, 0, 1), t))
        v = np.cross(t, u)

        def pt(i, a, h=0):
            f = i / 163
            q = f * 6.3 - a / (pi * 2)
            r = (
                max(0.11, c[i, 3])
                * (1 + 0.09 * sin(2 * pi * q) + 0.031 * sin(4 * pi * q))
                + h
            )
            return c[i, :3] + r * (u[i] * cos(a) + v[i] * sin(a))

        aa = ang(40)
        g.panel([[pt(i, a) for a in aa] for i in range(164)], "shell")
        for phase, d, color in [(0.45, 0.08, "silver"), (0.27, 0.16, "pearl")]:
            sweep(
                g,
                [pt(i, pi * 2 * (i / 163 * 6.3 - phase), d) for i in range(6, 151)],
                L(1.25, 0.39, 145),
                color,
            )
        # leaf ears and the facing inner shell
        c0 = vec((s * 74, 1093, -20))

        def ear(a, h):
            return c0 + vec(
                (
                    s * (57 * h + 4 * sin(pi * h) * sin(a)),
                    28 * h + (1 - h) ** 0.61 * 15 * cos(a),
                    -10 * h + 10 * (1 - h) * sin(a) - 3 * sin(pi * h),
                )
            )

        g.panel([[ear(a, k) for a in ang(24)] for k in L(0, 0.998, 16)], "ivory")
        g.panel(
            [
                [ear(a, k) + [0, 0, 1] for a in L(0.55, 2.24, 16)]
                for k in L(0.125, 0.862, 16)
            ],
            "petal",
        )
        sweep(g, [ear(0.38, k) + [0, 0, 0.7] for k in L(0.09, 0.97, 21)], 1.36, "pearl")
        knot(g, (95 * s, 1135, -0.7), (0.7 * s, 0.14, 0.79), 18 if s < 0 else 24)
        for j in range(2):
            p = (s * (100 + 10 * j), 1104 + j * 4, 4 - j * 9)
            cord(
                g,
                [(s * 96, 1137, 0), (s * (97 + 8 * j), 1126, 2 - j * 7), p],
                1.14,
                "!ArtBrass",
            )
            star_drop(g, p, 42 + j * 12)
    knot(g, (0, 1093, -192), (0, 0, -1), 23)
    for s in [-1, 1]:
        star_drop(g, (7 * s, 1075, -210), 36)
    g.finish()


regalia()
