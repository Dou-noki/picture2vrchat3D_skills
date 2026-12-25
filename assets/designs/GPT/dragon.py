def wing(s):
    g = Garment("Flight" + side(s), "Chest")

    def at(x, y, z):
        return vec((s * x, y, z))

    # rearward sweep leaves room for the long hair
    root = at(55, 906, -70)
    kn = at(300, 945, -327)
    guide = smooth(
        [
            (0.0, 55, 906, -70),
            (0.14, 111, 907, -94),
            (0.32, 166, 906, -96),
            (0.47, 216, 910, -94),
            (0.64, 261, 922, -128),
            (0.78, 276, 929, -211),
            (1, 300, 945, -327),
        ]
    )

    def spar(q):
        return at(*guide(q))

    sweep(g, [spar(q) for q in L(0, 1, 48)], L(8, 11, 48), "rib", sections=16)
    tips = [
        at(582, 954, -447),
        at(538, 710, -419),
        at(420, 669, -394),
        at(340, 717, -355),
        at(263, 709, -311),
        at(109, 810, -169),
    ]

    def bone(i, t):
        b = tips[i]
        if i == 5:
            return spar(1 - 0.28 * t)
        return (
            (1 - t) * kn
            + t * b
            + at(
                (32 - 8 * i) * sin(pi * t),
                (31 if i == 0 else 23) * sin(pi * t),
                11 * sin(t * pi),
            )
        )

    for i in range(5):

        def web(u, v):
            a = bone(i, v)
            b = bone(i + 1, v)
            return (
                a * (1 - u)
                + b * u
                + at(
                    (-85 if i == 0 else -1) * sin(u * pi) * v**1.62,
                    (44 if i == 0 else 62) * sin(u * pi) * v**1.44,
                    -14 * sin(pi * u) * sin(v * pi),
                )
            )

        g.panel(
            [[web(u, v) for u in L(0, 1, 32)] for v in L(0.015, 1, 34)],
            "membrane" if i in (1, 3) else "shade",
            flip=s < 0,
        )
        sweep(g, [web(u, 1) for u in L(0, 1, 45)], 2.2, "mulberry")
        sweep(
            g,
            [bone(i, t) for t in L(0, 1, 42)],
            L(13 if i == 0 else 8, 1.33, 42),
            "rib",
            sections=11,
        )
        sweep(
            g,
            [bone(i, t) + [0, 0, (1 - t) * 8 + 1] for t in L(0, 1, 42)],
            L(2.47, 0.35, 42),
            "pearl",
        )
    g.pin(kn, (0, 0, 1), 15, 13, "shell")
    g.emblem(kn + [0, 0, 11], (0, 0, 1), 11, 2, "silver", num=4)
    cord(
        g,
        [kn + [0, 0, 0], kn + [-16 * s, 17, 4], kn + [-34 * s, 22, 3]],
        L(10, 0.21, 25),
        "rib",
        n=24,
        sections=13,
    )
    g.finish()


def tail():
    g = Garment("Drake", "Hips")
    path, t = arc(
        [
            (3, 565, -100, 38),
            (46, 475, -240, 55),
            (207, 388, -336, 77),
            (348, 258, -351, 84),
            (365, 154, -340, 80),
            (264, 90, -363, 74),
            (-33, 74, -372, 68),
            (-294, 90, -352, 64),
            (-424, 168, -276, 58),
            (-432, 276, -185, 49),
            (-381, 338, -63, 43),
            (-313, 362, 16, 31),
            (-272, 325, 69, 17),
            (-298, 288, 99, 0.47),
        ],
        332,
    )
    U = unit(np.cross((0, 0, 1), t))
    V = unit(np.cross(t, U))

    def skin(j, a, d=0):
        return path[j, :3] + max(path[j, 3] + d, 0.1) * (U[j] * cos(a) + V[j] * sin(a))

    a = ang(48)
    g.panel([[skin(j, k) for k in a] for j in range(len(t))], "shell")
    for j in range(12, 322, 6):
        for k in range(17):
            idx = 2 * pi * (k + 0.5 * ((j // 6) % 2)) / 17
            start = j
            u = L(-1, 1, 7)
            g.panel(
                [
                    [
                        skin(
                            j + int((5 + off) * (1 - 0.44 * abs(v))),
                            idx + v * 0.173,
                            dep * (1 - 0.4 * abs(v)),
                        )
                        for v in u
                    ]
                    for off, dep in [(-5, 0.65), (-3, 2.0), (1, 3.0), (2, 1.4)]
                ],
                "dove" if (j + k) % 4 else "glass",
            )
    for j in range(12, 316, 10):
        a = pi if j < 189 else pi
        p = skin(j, a)
        n = unit(p - path[j, :3])
        cord(
            g,
            [p - n * 7, p + n * 7 + t[j] * 10, p + n * 11 + t[j] * 24],
            L(11, 0.33, 11),
            "orchid",
            n=10,
            sections=7,
        )
    g.finish()


for s in [-1, 1]:
    wing(s)
tail()
