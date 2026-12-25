"""Plush eight segment tail, sewn to the back centre beneath the divided train."""


def nebula():
    material("Comet", tex="art/Comet.png")
    path = vec(
        [
            [0, 563, -84, 13],
            [0, 466, -93, 18],
            [-16, 421, -161, 31],
            [-57, 385, -242, 34],
            [-134, 330, -269, 36],
            [-232, 266, -242, 45],
            [-253, 174, -176, 48],
            [-231, 111, -112, 41],
            [-165, 83, -80, 0.34],
        ]
    )
    d = L(0, 8, 9)
    curve = CubicSpline(d, path[:, :3], bc_type="natural")
    radius = PchipInterpolator(d, path[:, 3])

    def frame(t):
        p = curve(t)
        axis = unit(curve(t, 1))
        x = unit(np.cross([0.15, -0.13, 1], axis))
        z = np.cross(axis, x)
        return p, x, z

    def ca(t, a, off=0):
        p, x, z = frame(t)
        return p + (radius(t) + off) * (x * cos(a) + z * sin(a))

    g = Geo("Art_Comet")

    def tuft(q, u0, u1, v0, v1):
        w = np.linspace(u0, u1, q.shape[1])
        v = np.linspace(v0, v1, q.shape[0])
        g.grid(
            q,
            "Comet",
            ("Comet", L(0, 8, 9), [1, 1.5, 2.52, 3.49, 4.52, 5.55, 6.56, 7.58, 8]),
            False,
            np.stack(np.meshgrid(w, v), axis=-1),
            driver=8 * v,
        )

    rows = L(0, 8, 109)
    a = ang(60)
    p, x, z = frame(rows)
    w = radius(rows[:, None]) * (1 + 0.019 * np.cos(a[None, :] * 9 + rows[:, None] * 2))
    xyz = p[:, None] + w[:, :, None] * (
        x[:, None] * np.cos(a)[None, :, None] + z[:, None] * np.sin(a)[None, :, None]
    )
    tuft(xyz, 12 / 16, 16 / 16, 0, 1)
    for j, start in enumerate([1.66, 2.46, 3.71, 4.47, 5.23, 5.96, 6.68]):
        for i in range(5):
            at = 2 * pi * i / 5 + j * 2.41
            end = min(7.95, start + 1.13 + 0.27 * cos(j * 6 + i * 2))
            aa = 0.56 + 0.14 * sin(j * 3 + i)
            tt = L(0, 1, 17)[:, None]
            ss = L(-1, 1, 11)[None, :]
            bend = at + 0.26 * tt + 0.17 * sin(j * 7 + i) * np.sin(tt * pi)
            pat = []
            for k in range(len(tt)):
                f = tt[k, 0]
                t = start + (end - start) * f
                rnd = radius(t)
                reach = (
                    f**1.52 * (13 + 5 * cos(i * 2 + j)) + 2 - 11 * (1 - f) ** 4
                ) - rnd * 0.15 * ss[0] ** 2 * (1 - f)
                a = bend[k, 0] + ss[0] * aa * (1 - f**2 * 0.999)
                p, x, z = frame(t)
                pat.append(
                    p
                    + (rnd + reach[:, None])
                    * (x * np.cos(a)[:, None] + z * np.sin(a)[:, None])
                )
            band = [1, 8, 13, 14, 2][i]
            tuft(vec(pat), (band + 0.032) / 16, (band + 0.968) / 16, start / 8, end / 8)
    g.finish()


nebula()
