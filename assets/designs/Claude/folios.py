"""Cloth-bound octavo in palm space. Board, gilding, spine, leaves and reading ribbon."""


def folio():
    g = Garment("Codex", "Hand.R")

    def P(u, v, h=0):
        u *= 0.965
        v *= 0.956
        return vec(
            (
                -555 - 0.99755 * v + 0.06994 * h,
                948.06 + 0.06994 * v + 0.99755 * h,
                -62 - u,
            )
        )

    def rect(w, t, h, r, du=0, dv=0):
        return [
            P(du + i * (w - r) + r * cos(a), dv + j * (t - r) + r * sin(a), h)
            for k, (i, j) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1), (1, 1)))
            for a in L(k * pi / 2, (k + 1) * pi / 2, 6 if k < 4 else 1)
        ]

    def board(w, t, off, d, k, b):
        rims = [
            rect(w - inset, t - inset, off + z, 3)
            for z, inset in [(-d, 1), (-d + 0.85, 0), (d - 0.85, 0), (d, 0.89)]
        ]
        g.panel(rims, b)
        g.panel([rims[-1], [P(0, 0, off + d)] * len(rims[-1])], k)
        g.panel([rims[0], [P(0, 0, off - d)] * len(rims[0])], k)

    board(53, 87, 0, 9.2, "warm", "paper")
    for z in [-7.5, -4.2, -3.56, 0.441, 3.8, 6.7]:
        sweep(g, rect(53, 87, z, 3), 0.31, "paperLow", sections=4)
    for side0 in [-1, 1]:
        board(57, 91, side0 * 10.6, 1.83, "book", "bookDark")

        def flat(u, v, z=0):
            return P(u, v, side0 * (12.62 + z))

        for w, t, r in [(51, 86, 0.61), (47, 82, 0.37)]:
            sweep(g, rect(w, t, side0 * 12.52, 2.2), r, "thread", sections=6)
        for i in [-1, 1]:
            for j in [-1, 1]:
                motif(g, flat, 40 * i, 75 * j, 5, "piping", 8)
                sweep(
                    g,
                    [flat((47 - 19 * t) * i, (64 + 17 * t) * j) for t in L(0, 1, 4)],
                    0.36,
                    "piping",
                )
                for d in [0, 1]:
                    sweep(
                        g,
                        [
                            flat(
                                (26 - 13 * t if d else 43) * i,
                                (78 if d else 60 - 12 * t) * j,
                            )
                            for t in L(0, 1, 5)
                        ],
                        0.45,
                        "thread",
                    )
        motif(g, flat, 6, 23, 19.4, "piping", 12)
        g.pin(flat(6, 23), [0, side0, 0], 2.8, 0.72, "!ArtGilt")
        for j in [1, -1]:
            sweep(g, [flat(6, 23 + j * t) for t in L(22, 36, 6)], 0.47, "thread")
            g.pin(flat(6, 23 + j * 28), [0, side0, 0], 1.6, 0.6, "!ArtGilt", N=9)

    def spine(a, t, d=0):
        return P(55 + (6 + d) * cos(a), t, (12 + d) * sin(a))

    sew(g, spine, L(-pi / 2, pi / 2, 21), [-90.6, 90.6], "bookDark")
    for v in (85, 79, 53, 50, -10, -13, -78, -84):
        sweep(g, [spine(a, v, 0.2) for a in L(-pi / 2, pi / 2, 18)], 0.89, "thread")
    for v in (-90, 90):
        g.panel(
            [[spine(a, v) for a in L(-pi / 2, pi / 2, 19)], [P(54, v, 0)] * 19], "cacao"
        )
    g.panel(
        [
            [
                P(-27 + t * 6 + u * 6, -86 - 25 * t + 4 * t * abs(u), -4 + t * t * 8)
                for u in (-1, 0, 1)
            ]
            for t in L(0, 1, 8)
        ],
        "oxide",
    )
    g.finish()


folio()
