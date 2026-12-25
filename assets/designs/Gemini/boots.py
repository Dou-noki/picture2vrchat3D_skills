"""Lace tabs and iridescent split platforms."""


def aurora():
    # Thin film inspired stripes, on the model itself.
    from mathutils import Color

    m = 1024
    t = L(0, 1, m)[None, :]
    y = L(0, 1, 64)[:, None]
    pal = (
        vec(
            [
                [128, 86, 186],
                [102, 103, 196],
                [105, 179, 234],
                [242, 222, 251],
                [194, 135, 233],
                [112, 95, 205],
                [87, 84, 152],
                [143, 126, 209],
                [249, 172, 239],
                [153, 148, 254],
                [155, 225, 255],
                [255, 233, 255],
                [162, 111, 222],
                [128, 86, 186],
            ]
        )
        / 255.0
    )
    tint = PchipInterpolator(L(0, 1, len(pal)), pal)(t)
    shine = vec([0.72, 0.8, 0.9]) * (1 - 0.33 * (y - 0.46) ** 2)[:, :, None]
    glow = (
        0.68 * np.exp(-np.square((t - 0.456) / 0.007))
        + 0.53 * np.exp(-np.square((t - 0.39) / 0.015))
        + 0.33 * np.exp(-np.square((t - 0.562) / 0.008))
        + 0.52 * np.exp(-np.square((t - 0.647) / 0.004))
    )
    clr = np.clip(
        tint * shine + (glow * np.exp(-np.square((y - 0.5) / 0.53)))[:, :, None] + 0.06,
        0,
        1.0,
    )
    im = bpy.data.images.new("Aurora", width=m, height=64, alpha=True)
    im.pixels.foreach_set(
        np.concatenate([clr, np.ones((64, m, 1))], axis=2).astype("f").ravel()
    )
    im.filepath_raw = str(Path("art/Aurora.png").resolve())
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)
    material("Cl_Prism", tex="art/Aurora.png")


aurora()


def platforms(s):
    g = Garment("Boot_" + side(s), foot(s))
    sec = smooth(
        [
            [-32, 44, 109, -69],
            [-22, 46, 111, -71],
            [10, 46, 111, -71],
            [17, 45, 109, -70],
            [27, 44, 106, -69],
            [39, 42, 100, -68],
            [49, 41, 92, -67],
            [59, 38, 71, -67],
            [68, 37, 44, -67],
            [84, 36, 22, -68],
            [92, 35, 14, -68],
            [110, 34, 6, -64],
            [135, 34, 6, -65],
        ]
    )

    def shoe(a, y, d=0):
        u, z = sin(a), cos(a)
        k = 1 / (abs(u) ** 2.86 + abs(z) ** 2.86) ** (1 / 2.86)
        w, f, b = sec(y)
        high = ramp(35, -10, y) * (
            3 * ramp(0.82, 0.99, z) + 10 * np.exp(-(((z + 0.37) / 0.202) ** 2))
        )
        return vec(
            [
                s
                * (
                    55.42
                    + (w * (1 - 0.162 * np.exp(-(((z + 0.242) / 0.426) ** 2))) + d)
                    * u
                    * k
                ),
                y + high,
                (f + b) / 2 + ((f - b) * 0.5 + d) * k * z,
            ]
        )

    def lift(profile, k):
        g.panel([[shoe(a, y, d) for a in ang(84)] for y, d in profile], k)

    lift(
        [(-31.5, -0.93), (-31.3, 0.1), (-29.0, 1.4), (-26.0, 1.5), (-24.0, 0.88)],
        "sole",
    )
    g.panel(
        [
            np.tile(vec([s * 55.42, -25, 5]), (85, 1)),
            [shoe(a, -31.5, -0.93) for a in ang(84)],
        ],
        "sole",
    )
    lift(
        [
            (-25.0, 1.0),
            (-22.0, 1.85),
            (-7.0, 1.8),
            (4.0, 1.6),
            (9.0, 1.41),
            (12.0, 0.98),
        ],
        "Prism",
    )
    lift([(11, 1.3), (13, 2), (16, 2.1), (18, 1.35), (19, 0.3)], "deep")
    for y, c in [(-24.4, "lilac"), (10, "champagne")]:
        line_trim(g, [shoe(a, y, 1.6) for a in ang(84)], c, 0.85)
    lift([(y, 0) for y in L(18, 89, 27)], "night")
    lift([(76, 0.8), (83, 2.0), (89, 3.0), (89.5, -1.0), (92, -9.0)], "indigo")

    def mary(a, t):
        y = 56 + 33 * ramp(0.12, 1.96, abs(a))
        return shoe(a, y + 14 * t, 1.8)

    sew(g, mary, ang(84), L(0, 1, 7), "bluebell")
    line_trim(
        g,
        [shoe(a, 34.0 + 4.3 * cos(a), 0.72) for a in L(-1.1, 1.1, 36)],
        "indigo",
        0.94,
    )
    for j in [-1, 1]:
        line_trim(
            g,
            [shoe(j * (0.88 + 0.29 * t), 36 + 30 * t, 0.86) for t in L(0, 1, 19)],
            "violet",
            0.97,
        )
    line_trim(g, [mary(a, 0.1) for a in ang(84)], "lilac", 0.89)
    line_trim(g, [mary(a, 0.94) for a in ang(84)], "shade", 1.11)
    # small bows at the heel
    for j in [-1, 1]:
        pts = []
        for t in L(0, 1, 21):
            a = sin(t * pi) ** 0.68
            c = vec(
                [
                    55.4 * s + j * 43 * a,
                    68 + 26 * a - 27 * t,
                    -72 - 18 * sin(2 * t * pi),
                ]
            )
            pts.append([c + [0, (6 + 16 * a) * w, 0] for w in L(-1, 1, 7)])
        g.panel(pts, "night")
        c = vec([s * 55.4, -4, -72])
        g.panel(
            [
                [
                    [
                        s * 55.4 + j * (9 + t * 25) + v * 12,
                        64 - t * 58 + v * j * 7,
                        -79 - 10 * sin(pi * t),
                    ]
                    for v in [-1, 1]
                ]
                for t in L(0, 1, 19)
            ],
            "indigo",
        )
    bead(g, [s * 55.4, 65, -87], [0, 0, -1], 11, 10, 9, "shade")
    flare(g, [s * 55.4, 65, -96], [0, 0, -1], 9)
    flare(g, shoe(1.24, 74, 5), [s, 0.08, 0.4], 11, tilt=0.12)

    def sock(y, d):
        return [cross_section_cache[y](a, d) for a in ang(52)]

    high = 257 if s > 0 else 201
    cross_section_cache = {
        y: cross_section(body, y, s) for y in range(161, high + 1, 4)
    }
    g.panel([sock(y, 2.0) for y in cross_section_cache], "night" if s > 0 else "shade")
    top = 235 if s > 0 else 183

    def ruche(a, u, d=0):
        y = 89 + u * (top - 89)
        pulse = sin(u * 18 * pi * 0.44 + sin(a * 3 + u * 5) * 1.33)
        z = -27 + u * 5 - 4 * sin(u * pi)
        rr = (
            44
            + 2 * u
            + 3.6 * sin(pi * u)
            + 4.8 * pulse * sin(pi * u)
            + 1.55 * cos(a * 4)
            + d
        )
        return vec(
            [
                s * (55.5 + u * 5 + rr * sin(a)),
                y + u * 4 * cos(a * 3) + 3.3 * cos(2 * a + u * 14),
                z + rr * cos(a),
            ]
        )

    for start, stop, k in [
        (0, 0.94, "silk"),
        (0.94, 0.973, "lilac"),
        (0.973, 1, "silk"),
    ]:
        sew(g, ruche, ang(68), L(start, stop, int(56 * (stop - start)) + 3), k)
    for u in (0, 1):
        g.panel([[ruche(a, u, d) for a in ang(68)] for d in [0, -2, -17]], "lilac")
        line_trim(g, [ruche(a, u, 0.27) for a in ang(68)], "seam", 0.95)
    g.finish()


for s in [-1, 1]:
    platforms(s)
g = Garment("Garter", leg(-1))


def elastic(y, d):
    f = cross_section(body, y, -1)
    return [f(a, d) for a in ang(54)]


for start, stop, k in [(433, 436, "ink"), (436, 453, "night"), (453, 456, "bluebell")]:
    g.panel([elastic(y, 2.15) for y in L(start, stop, 4)], k)
p = cross_section(body, 445, -1)(0.48, 4)
flare(g, p, [-0.45, 0, 1], 14)
cord(g, [p + [0, -13, 0], p + [1, -24, 1], p + [0.4, -34, 0]], 0.92, "gold")
flare(g, p + [0.4, -40, 0], [-0.45, 0, 1], 7.2)
g.finish()
