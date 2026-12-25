"""Sunburst asters, pleated bow loops, tassels and the goldwork repeated on the binding."""

L = np.linspace


def plane(n):
    n = unit(n)
    u = unit(np.cross((0, 1, 0), n))
    return u, np.cross(n, u), n


def flower(g, c, n, r, full=True, phase=0):
    U, V, N = plane(n)
    c = vec(c)

    def pos(x, y, z):
        return c + r * (x * U + y * V + z * N)

    # Two imbricated tiers of pointed silk petals. Central ridge catches warm light.
    tiers = (
        [
            (12, 0.99, 0.184, 0.135, 0.0, ("oxide", "sienna", "tangerine")),
            (12, 0.79, 0.148, 0.185, 0.133, ("sun", "copper", "tangerine")),
        ]
        if full
        else [(12, 0.95, 0.17, 0.13, 0.0, ("copper", "tangerine", "sun"))]
    )
    if full:
        g.disc(c - 0.052 * r * N, N, 0.675 * r, "cacao")
    for layer, (count, length, width, curl, floor, colors) in enumerate(tiers):
        for i in range(count):
            a = phase + 2 * pi * (i + layer * 0.491) / count
            d = cos(a) * U + sin(a) * V
            b = -sin(a) * U + cos(a) * V

            def petal(x, t, h=0.0):
                w = width * (0.07 + 0.93 * sin(pi * t**0.851) ** 0.89)
                along = (0.12 + (length - 0.12) * t) * (0.982 + 0.018 * cos(i * 3.46))
                z = (
                    floor
                    + curl * (0.4 + 0.98 * sin(t * pi) - 0.44 * t)
                    + 0.06 * t * t
                    + 0.038 * x * x
                    - 0.047 * x
                    + 0.065 * (1 - abs(x)) ** 2
                )
                return c + r * (
                    d * along + b * (w * x + 0.045 * sin(t * pi)) + N * (z + h)
                )

            steps = L(0.002, 0.998, 9)
            sew(
                g,
                petal,
                [-1, -0.66, -0.2, 0, 0.22, 0.6, 1],
                steps,
                colors[i % 2],
                reverse=True,
            )
            if full:
                g.panel(
                    [
                        [petal(-0.11 * (1 - t), t, 0.012), petal(0.04, t, 0.012)]
                        for t in steps[1:-1]
                    ],
                    "apricot" if layer else "sun",
                )
                g.panel(
                    [[petal(x, t, 0.001) for x in (-1, -0.92)] for t in steps],
                    colors[2],
                    flip=True,
                )
    for radius, z, k in [
        (0.276, 0.316 if full else 0.158, "sienna"),
        (0.216, 0.367 if full else 0.207, "!ArtGilt"),
        (0.17, 0.409 if full else 0.245, "honey"),
    ]:
        g.pin(pos(0, 0, z), N, r * radius, r * 0.103, k, N=22)
    if full:
        g.trim(pos(0, 0, 0.404), N, 0.243 * r, 0, 0.022 * r, "!ArtBrass", N=24)
        g.pin(pos(-0.053, 0.071, 0.496), N, 0.06 * r, 0.016 * r, "light", N=12)


def bow(g, c, n, r, angle=0, tails=1, aspect=0.92):
    U, V, N = plane(n)
    U, V = U * cos(angle) + V * sin(angle), V * cos(angle) - U * sin(angle)
    c = vec(c)
    for s in (-1, 1):

        def wing(x, t):
            return c + r * (
                s * U * (0.06 + 1.13 * t - 0.07 * sin(x * 3.45) * t * t)
                + V * (0.43 * t + (0.10 + 0.423 * t) * x)
                + N
                * (
                    0.08
                    + 0.24 * sin(pi * t)
                    + 0.088 * x * x
                    + 0.053 * sin(6 * x + 0.71)
                )
            )

        ts = L(0, 1, 17)
        xs = L(-1, 1, 19)
        g.panel(grid2(wing, xs, ts), "velour", flip=s > 0)
        g.panel(
            [[wing(x, t) - N * r * (0.04 + 0.14 * t) for x in xs] for t in ts], "ink"
        )
        g.panel(
            [[wing(x, 1) - N * r * v for x in xs] for v in (0, 0.06, 0.15, 0.18)],
            "cacao",
        )
        for x in (-1, 1):
            g.panel(
                [
                    [wing(x, t) - N * r * (0.04 + 0.14 * t) * v for v in (0, 0.5, 1)]
                    for t in ts
                ],
                "ink",
            )
            sweep(g, [wing(x, t) for t in ts], r * 0.019, "ink")
        if tails:

            def band(x, t):
                return c + r * (
                    s * U * (t * 0.45 + 0.32 * x * (0.4 + 0.6 * t) + 0.12)
                    + V
                    * (-aspect * t * (1.38 + 0.24 * s) + t**4 * (0.22 * abs(x) - 0.02))
                    + N
                    * (
                        0.054
                        + 0.079 * sin(2 * pi * t)
                        + 0.056 * sin(4 * x)
                        + 0.076 * x * x
                        + (0.25 if n[1] < 0.02 else 0.764) * t
                    )
                )

            sew(g, band, xs, ts, "mourning")
            g.panel(
                [[band(x, t) + N * 0.36 for x in xs] for t in (0.91, 0.938)], "thread"
            )
            sweep(g, [band(x, 1) for x in xs], r * 0.022, "ink")
    g.pin(c + N * 0.16 * r, N, r * 0.23, r * 0.186, "cacao")


def tassel(g, c, size, fall=0, silk="ivory", tilt=0, depth=0.05):
    c = vec(c)
    axis = unit((tilt, -1, depth))
    if fall:
        sweep(g, [c, c + axis * fall], size * 0.032, "!ArtBrass")
        for y in L(0.06, 0.99, 5):
            g.pin(
                c + axis * fall * y,
                axis,
                size * (0.093 if y == 0.99 else 0.058),
                0.078 * size,
                "!ArtGilt",
                N=10,
            )
        c = c + axis * fall
    u, v, n = axes(axis)
    aa = ang(48)

    def radius(t):
        return np.interp(
            t,
            [0, 0.065, 0.14, 0.21, 0.33, 0.75, 0.97, 1],
            [0.024, 0.094, 0.082, 0.078, 0.10, 0.136, 0.167, 0.149],
        )

    def silkpt(a, t):
        r = radius(t) + 0.009 * sin(a * 13.0 + t)
        return c + size * (
            n * (t + 0.016 * sin(a * 5) * t**3) + r * (u * cos(a) + v * sin(a))
        )

    sew(g, silkpt, aa, L(0, 1, 17), silk)
    g.panel([[silkpt(a, t) for a in aa] for t in [1, 0.17]], "shadow")
    for t in (0.082, 0.14, 0.164):
        g.trim(c + axis * size * t, n, 0.087 * size, 0, 0.02 * size, "!ArtGilt", N=18)
    for a in ang(8)[:-1]:
        pp = [
            silkpt(a, t) + 0.005 * size * (u * cos(a) + v * sin(a))
            for t in L(0.18, 1, 14)
        ]
        sweep(g, pp, 0.0065 * size, "rose" if silk == "ivory" else "oxide", sections=4)


def motif(g, point, x, y, r, k="thread", n=12):
    for j in range(n):
        a = j * 2 * pi / n
        d = cos(a)
        v = sin(a)
        g.panel(
            [
                [
                    point(x + r * (u * d - b * v), y + r * (u * v + b * d))
                    for b in [-w, 0, w]
                ]
                for u, w in [(0.125, 0.009), (0.61, 0.126), (0.79, 0.096), (1, 0.002)]
            ],
            k,
        )
