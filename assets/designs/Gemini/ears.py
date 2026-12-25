"""Twin pinnae with separate concha / inner fur, pinned braided coils, asymmetric star cascades."""


def new_pinna(s):
    k = side(s)
    b = "Pinna" + k + "0"
    g = Garment("Pinna" + k, b)
    # Ears lean out from the temples. The V of the concha is recessed.
    rows = vec(
        [
            [46, 1205, -32],
            [54, 1225, -29],
            [89, 1258, -31],
            [108, 1275, -33],
            [112, 1277, -35],
            [114, 1270, -35],
            [115, 1248, -32],
            [113, 1222, -33],
            [107, 1198, -39],
            [94, 1183, -43],
            [69, 1193, -38],
        ]
    )
    rows[:, 0] *= s
    rows = vec([*rows, rows[0]])
    c = vec([92 * s, 1224, -40])
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rows, axis=0), axis=1) ** 0.72)]
    path = CubicSpline(d, rows, bc_type="periodic")(L(0, d[-1], 73))

    def layer(amp, z):
        return (
            c
            + (path - c) * amp
            + vec([0, 0, z])
            + vec([0.14 * s, 0.0, 0.0]) * (path[:, 1:2] - 1224) * amp * 0.1
        )

    def sideband(rings_, k0):
        g.panel([layer(a, z) for a, z in rings_], k0, flip=s < 0)

    def blue(rings_, band):
        pp = vec([layer(a, z) for a, z in rings_])
        uu = 0.5 + 0.465 * np.clip((s * pp[:, :, 0] - 81) / 36, -1, 1)
        vv = np.clip(1 - (pp[:, :, 1] - 1173) / 131, 0.01, 0.98)
        g.grid(
            pp,
            "Fringe",
            b,
            s < 0,
            np.stack([np.broadcast_to((band + uu) / 16, vv.shape), vv], axis=-1),
        )

    blue([(0.001, -30), (0.26, -28), (0.57, -22), (0.76, -14), (0.94, -5), (1, 1)], 2)
    sideband([(1, 1), (0.998, 4), (0.964, 6)], "ink")
    blue([(0.965, 6), (0.909, 8.5), (0.86, 9), (0.805, 9), (0.756, 7.5)], 4)
    sideband([(0.76, 7.5), (0.726, 6.6), (0.696, 4)], "shade")
    sideband([(0.7, 4), (0.686, 2), (0.666, -1)], "mauve")
    sideband([(0.67, -1), (0.51, -3), (0.34, -4), (0.14, -5), (0.001, -5.3)], "lip")
    for i, (a, t) in enumerate([(0, 0), (4, 3), (8, 2), (12, -1), (16, -6)]):
        x = 75 + a
        g.path(
            [
                (s * x, 1205 + t, -22, 4, 3),
                (s * (x + 6), 1217 + t, -24, 9, 6),
                (s * (x + 10), 1228 + t, -25, 6, 4),
                (s * (x + 16), 1234 + t + (9 if i in (0, 2) else 0), -18, 0.1, 0.07),
            ],
            cloth(["lilac", "silk", "pearl", "snow", "lilac"][i]),
            steps=16,
            res=10,
            bone=b,
        )
    g.finish()
    # A twisted double-bun, arranged radially around a low concealed anchor.
    h = Geo("Art_Orbit" + k)
    cen = vec([107 * s, 1164, -86])
    n = unit([0.73 * s, 0.13, 0.7])
    u, v, n = axes(n)
    u *= s
    for j in range(5):
        a = pi * 2 * j / 5
        path0 = []
        for t in L(0.01, 1, 12):
            th = a + t * 2.19
            radius = 17 + 14 * sin(t * pi) - 17 * t**3
            p = cen + radius * (u * cos(th) + v * sin(th)) + (-29 + 63 * t) * n
            path0.append(
                [*p, 2 + 17 * sin(pi * t) ** 0.35, 2 + 13 * sin(pi * t) ** 0.32]
            )
        strand(h, path0, n, band=[8, 3, 2, 4, 9][j], turn=0.15, steps=36)
    for j in range(3):
        path0 = []
        for t in L(0, 1, 10):
            th = 3.7 + t * 4.5 + j * 2.05
            radius = 28 + 20 * sin(pi * t) + j * 1.6
            p = cen + radius * (u * cos(th) + v * sin(th)) + (-22 + 42 * t) * n
            path0.append(
                [
                    *p,
                    0.07 + (3.1 if not j else 1.3) * sin(pi * t),
                    0.06 + 1.5 * sin(pi * t),
                ]
            )
        strand(h, path0, n, band=6, steps=46, res=10)
    for j in [1, -1]:
        path0 = []
        for t in L(0, 1, 17):
            th = 0.59 + t * 5.6
            radius = 31 - 28 * t
            p = cen + radius * (u * cos(th) + v * sin(th)) + j * (3 + 32 * t) * n
            path0.append(
                [*p, 1.5 + 14 * sin(pi * t) ** 0.48, 0.8 + 10 * sin(pi * t) ** 0.45]
            )
        strand(h, path0, n, band=9, turn=0.2, steps=55)
    h.finish()
    g = Garment("Sign" + k, "Head")
    if s > 0:
        bead(g, [82, 1164, 41], [0.715, 0.045, 0.83], 9, 13, 9, "gold")
        bead(g, [73, 1132, 43], [0.48, 0.05, 1], 3, 4, 6, "gold")
        flare(g, [86, 1164, 47], [0.715, 0.045, 0.83], 34, tilt=0.145, bright=True)
        flare(g, [73, 1132, 47], [0.48, 0.05, 1], 11, tilt=-0.12)
        for j in range(4):
            if j % 2 == 0:
                flare(
                    g, [111, 1113 - 19 * j, 4], [0.78, 0, 0.74], 8 + 1.8 * j, tilt=-0.13
                )
            else:
                bead(
                    g,
                    [111, 1113 - 19 * j, 4],
                    [0.78, 0, 0.74],
                    3.35,
                    3.35,
                    3,
                    "champagne",
                )
        cord(g, [[94, 1162, 41], [111, 1128, 4], [111, 1055, 4]], 0.85, "gold")
    else:
        bead(g, [-131, 1140, -56], [-0.57, 0, 1], 4, 4, 7, "gold")
        flare(g, [-134, 1140, -51], [-0.57, 0, 1], 12, tilt=0.13)
        cord(g, [[-129, 1135, -58], [-123, 1107, -44], [-119, 1075, -30]], 0.82, "gold")
        for j in range(3):
            flare(
                g,
                [-129 + 4 * j, 1117 - 21 * j, -44 + j * 7],
                [-0.57, 0, 1],
                7 + j,
                tilt=0.17,
            )
    g.finish()


for s in [-1, 1]:
    new_pinna(s)
