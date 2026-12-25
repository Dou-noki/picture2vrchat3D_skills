L = np.linspace
swatch(
    json.loads(Path("../design.json").read_text("utf8"))["brief"]["palette"]["cloth"]
)


def rings(g, ctrl, k, rig=None, N=64, steps=28):
    a = np.linspace(-pi, pi, N + 1)[None, :]
    y, w, z, b = arc(ctrl, steps)[0].T
    p = np.stack(
        (
            w[:, None] * np.sin(a),
            y[:, None] + 0 * a,
            z[:, None] + b[:, None] * np.cos(a),
        ),
        axis=2,
    )
    g.panel(p, k, rig)


materialSet(
    dict(
        pearl="fff6ee",
        gold="e8be93",
        bronze="ab7791",
        champagne="ffe5c4",
        ink2="342548",
        wine="674979",
        night2="211f46",
        nova="9f66d0",
        gem="a67fea",
        bluebell="7464cf",
        leaf="e7cafe",
        opal="ffd9ff",
        orchid="ef89dc",
        lotus="f6b7e2",
        shade="533d95",
        turquoise="7fcdff",
        mauve="9c6797",
        lip="ec9ac0",
        dust="d696c2",
    )
)


# A two-sided, faceted four point star with inset metal seat and alternating faces.
def flare(g, c, n, r, rig=None, tilt=0, drop=1.22, bright=False):
    u, v, n = axes(n)
    c = vec(c)
    u, v = cos(tilt) * u + sin(tilt) * v, cos(tilt) * v - sin(tilt) * u

    def ring(a, d):
        return np.array(
            [
                c + n * d * r + r * a * (u * x + v * y)
                for x, y in [
                    (1, 0),
                    (0.254, 0.249),
                    (0, 1.03),
                    (-0.24, 0.24),
                    (-1, 0),
                    (-0.239, -0.23),
                    (0, -drop),
                    (0.244, -0.23),
                    (1, 0),
                ]
            ]
        )

    g.panel([ring(0.001, -0.08), ring(1.03, -0.035), ring(1.038, 0.01)], "ink2", rig)
    g.panel([ring(1.038, 0.01), ring(0.956, 0.066)], "gold", rig)
    g.panel(
        [ring(0.956, 0.066), ring(0.857, 0.083)],
        "pearl" if bright else "champagne",
        rig,
    )
    pp = ring(0.887, 0.083)
    oc = ring(0.005, 0.278)
    for i, color in enumerate(
        ["opal", "lotus", "pearl", "mist", "bluebell", "turquoise", "shade", "orchid"]
    ):
        g.panel([pp[i : i + 2], oc[i : i + 2]], color, rig)
    if r > 15:
        a = c + 0.17 * r * u + 0.1 * r * v + 0.23 * r * n
        g.emblem(a, n, r * 0.117, 0.36, "snow", rot=0.07, num=4, rig=rig, inner=0.255)


def strand(
    g,
    ctl,
    guid,
    mat="Fringe",
    band=3,
    rig="Head",
    turn=0,
    steps=48,
    v=(0.01, 0.99),
    res=16,
):
    # Flattened, brushed volume. The closed seam faces the interior.
    from scipy.interpolate import PchipInterpolator

    q, t = arc(ctl, steps)
    d = np.r_[
        0, np.cumsum(np.linalg.norm(np.diff(vec(ctl)[:, :3], axis=0), axis=1) ** 0.8)
    ]
    q[:, 3:] = PchipInterpolator(d, vec(ctl)[:, 3:])(L(0, d[-1], steps + 1))
    u = unit(np.cross(vec(guid), t))
    w = unit(np.cross(t, u))
    if np.min(np.sum(u[1:] * u[:-1], axis=1)) < 0.3:
        raise ValueError(("lock folded", ctl[0]))
    a = L(-pi, pi, res + 1)[None, :, None]
    b = L(0, turn, steps + 1)[:, None]
    u, w = u * np.cos(b) + w * np.sin(b), w * np.cos(b) - u * np.sin(b)
    p = (
        q[:, None, :3]
        + u[:, None, :] * np.sin(a) * q[:, None, 3:4]
        + w[:, None, :] * np.cos(a) * q[:, None, 4:5]
    )
    x = np.interp(
        L(-1, 1, res + 1),
        [-1, -0.56, -0.49, -0.36, 0, 0.36, 0.49, 0.56, 1],
        [0.46, 0.05, 0.01, 0.092, 0.5, 0.908, 0.99, 0.95, 0.54],
    )
    if mat == "Crown":
        x = (x + band) / 12
    else:
        x = (x + band) / 16
    y = L(*v, steps + 1)
    g.grid(p, mat, rig, False, np.stack(np.meshgrid(x, y), axis=-1))
    return p


def leg(s):
    return "UpperLeg." + side(s)


def calves(s):
    return "LowerLeg." + side(s)


def cross_section(ob, y, s):
    m = ob.data
    p = np.array([v.co[:] for v in m.vertices]) * 10
    e = np.array([edge.vertices[:] for edge in m.edges])
    e = e[(np.prod(p[e, 1] - y, axis=1) <= 0) & (p[e[:, 0], 0] * s > 0)]
    a, b = p[e].transpose(1, 0, 2)
    q = a + (b - a) * ((y - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12))[:, None]
    c = (q.min(0) + q.max(0)) / 2
    ang0 = np.arctan2((q[:, 0] - c[0]) * s, q[:, 2] - c[2])
    r = np.linalg.norm(q - c, axis=1)

    def pt(a, d=0.0):
        return c + (np.interp(a, ang0, r, period=pi * 2) + d) * vec(
            [s * sin(a), 0, cos(a)]
        )

    return pt
