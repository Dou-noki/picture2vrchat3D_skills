L = np.linspace
palette(
    dict(
        Brass="9c90ae",
        Gilt="dfd5ee",
        Artg="b6aecf",
        Light="fff8fe",
        Ice="e7efff",
        Spinel="ab8ec8",
    )
)


def knot(g, c, n, r, tilt=0.0):
    # Interlace a single smooth six-petal ribbon, sockets at the rear.
    u, v, n = axes(n)
    c = vec(c)
    g.pin(c, n, r * 0.76, r * 0.21, "silver", N=25)
    for i in range(6):
        a = tilt + i * pi / 3
        U = cos(a) * u + sin(a) * v
        V = -sin(a) * u + cos(a) * v

        def link(t):
            return c + r * (
                (0.516 + 0.415 * cos(t)) * U
                + (0.51 * sin(t) + 0.171 * cos(t)) * V
                + (0.217 + 0.125 * sin(t + 0.89)) * n
            )

        arc1 = [link(t) for t in L(-pi, pi, 37)]
        sweep(g, arc1, r * 0.132, "!ArtBrass", sections=8)
        sweep(g, vec(arc1) + n * r * 0.038, r * 0.113, "pearl", sections=8)
    g.pin(c + n * r * 0.312, n, r * 0.209, r * 0.121, "!ArtSpinel", N=15)
    g.pin(c + n * r * 0.425 - v * r * 0.066, n, r * 0.064, r * 0.042, "pearl")


def star_drop(g, p, h):
    p = vec(p)
    cord(g, [p, p - [0, h * 0.5, 0], p - [0, h, 0]], 0.88, "!ArtBrass")
    for j in [0, 0.35, 0.93]:
        bead(g, p - [0, h * j, 0], (0, 0, 1), 2.1, 2.56, 2.1, "!ArtGilt", N=10)
    g.emblem(p - [0, h * 0.62, 0], (0, 0, 1), 5, 0.91, "!ArtBrass", num=4)
    g.emblem(p - [0, h * 0.62, -1], (0, 0, 1), 3.4, 0.95, "moon", num=4)
    y = p - [0, h * 0.935, 0]
    g.rim(
        y,
        vec((0, -1, 0)),
        [
            (0.45, -0.1),
            (2.7, 0.7),
            (2.26, 5),
            (4.4, 18),
            (6.0, 24),
            (5.8, 25),
            (0.17, 24),
        ],
        "Cl_dove",
        num=18,
    )
    g.trim(y - [0, 3, 0], (0, 1, 0), 2.6, 0, 0.77, "!ArtBrass", N=12)
