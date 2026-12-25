# Art / dress making tools. Millimetres, +Y vertical, front +Z.
from scipy.interpolate import PchipInterpolator


def swatch(items):
    for k, c in items.items():
        material("Cl_" + k, c)


swatch(
    dict(
        silk="f9f8ff",
        snow="fffefe",
        frost="e1e7ff",
        lilac="bbc9f7",
        periwinkle="98aeef",
        dusk="7183c8",
        seam="555a94",
        ink="24284b",
        rim="3c416d",
        night="292f58",
        deep="1f2445",
        indigo="373f72",
        violet="5361ab",
        cobalt="4c69cf",
        blue="6084f1",
        mist="9ad7ff",
        ice="c2f5ff",
        aqua="74ccff",
        glove="424882",
        sole="292e58",
        platinum="f5edda",
        belt="474f82",
    )
)


def cloth(k):
    return k[1:] if k.startswith("!") else "Cl_" + k


def joint(a, b, f):
    f = float(np.clip(f, 0, 1))
    return [(n, v) for n, v in [(a, 1 - f), (b, f)] if v > 0.0001]


def trunk(p):
    x, y, z = p
    if y > 833:
        return [("Chest", 1)]
    if y < 733:
        return [("Hips", 1)]
    if y > 780:
        return joint("Spine", "Chest", ramp(784, 832, y))
    return joint("Hips", "Spine", ramp(734, 782, y))


def side(s):
    return "L" if s > 0 else "R"


def limb(s):
    k = "." + side(s)

    def fn(p):
        x = abs(p[0])
        if x < 382:
            # A wide near-linear section stops the inner pile reversing at a bent elbow.
            t = float(np.clip((x - 158.0) / 224.0, 0.0, 1.0))
            f = min(t, 1.0 - t)
            q = (f * f / 0.24 if f < 0.12 else f - 0.06) / 0.88
            return joint("UpperArm" + k, "LowerArm" + k, q if t <= 0.5 else 1.0 - q)
        # A metal clasp and cuff belong to the forearm, not the rotating hand.
        return [("LowerArm" + k, 1.0)]

    return fn


def foot(s):
    k = "." + side(s)

    def fn(p):
        x, y, z = p
        if y >= 72:
            return joint("Foot" + k, "LowerLeg" + k, ramp(70, 123, y))
        return joint("Foot" + k, "Toe" + k, 0.89 * ramp(46, 91, z))

    return fn


def weightTransfer(ob, weights):
    groups = {}
    for i, p in enumerate(weights):
        for name, v in p:
            if v <= 1e-5:
                continue
            groups.setdefault((name, round(v, 5)), []).append(i)
    for (name, v), ids in groups.items():
        assert name in arm.data.bones, name
        (ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)).add(
            ids, v, "REPLACE"
        )


class Garment(Geo):
    def __init__(self, name, rig=trunk):
        super().__init__("Art_" + name)
        self.rig = rig
        self.pending = []

    def grid(self, pt, mat, bone=None, reverse=False, uv=None, driver=None):
        if bone == "Head":
            bone = None
        n0 = len(self.p)
        super().grid(pt, mat, "Chest", reverse, uv)
        self.pending.append((n0, len(self.p), bone or self.rig))

    def finish(self):
        self.weights = {}
        for i, j, fn in self.pending:
            if isinstance(fn, str):
                self.weights.setdefault((fn, 1.0), []).extend(range(i, j))
                continue
            for k in range(i, j):
                for n, v in fn(self.p[k]):
                    if v > 0.0001:
                        self.weights.setdefault((n, round(v, 5)), []).append(k)
        return super().finish()

    def panel(self, p, k, rig=None, flip=False):
        self.grid(p, cloth(k), rig, flip)

    def seam(self, ctrl, r, k, steps=20, guide=(0, 0, 1), rig=None, res=7):
        t = vec(ctrl)
        if t.shape[1] == 3:
            t = np.column_stack([t, np.broadcast_to(r, (len(t),))])
        if np.linalg.norm(np.cross(unit(guide), unit(t[1, :3] - t[0, :3]))) < 0.03:
            guide = (0, 1, 0)
        self.path(t, cloth(k), steps, res, guide, rig)

    def pin(self, c, n, r, h, k, rig=None, N=16, oval=1):
        self.sphere(vec(c), unit(n), r, h, cloth(k), N, rig, oval)

    def trim(self, c, n, r, d, t, k, rig=None, N=32):
        self.pipe(vec(c), unit(n), r, d, t, cloth(k), N, rig)

    def emblem(self, c, n, r, h, k, rot=0, num=5, rig=None, sharp=0.17, inner=0.5):
        self.star(vec(c), unit(n), r, h, cloth(k), rot, sharp, inner, num, rig)

    def jewel(self, c, n, r, rot=0, m="!ArtGilt", rig=None):
        c = vec(c)
        n = unit(n)
        self.emblem(c, n, r * 1.04, r * 0.12, "!ArtBrass", rot, rig=rig)
        self.emblem(c + n * r * 0.09, n, r * 0.97, r * 0.15, m, rot, rig=rig)
        self.emblem(
            c + n * r * 0.25,
            n,
            r * 0.39,
            r * 0.03,
            "!ArtLight",
            rot + 0.15,
            4,
            rig,
            0.11,
            0.32,
        )
        u, v, _ = axes(n)
        self.pin(
            c + (v * 0.39 - u * 0.15 + n * 0.26) * r,
            n,
            max(0.5, r * 0.085),
            0.4,
            "snow",
            rig,
            10,
        )

    def disc(self, c, n, r, k, rig=None):
        c = vec(c)
        n = unit(n)
        self.rim(
            c,
            n,
            [
                (0.04, -0.55 * r),
                (0.9 * r, -0.42 * r),
                (r, -0.21 * r),
                (r, 0),
                (0.92 * r, r * 0.12),
                (0.03, r * 0.17),
            ],
            cloth(k),
            36,
            rig,
        )


def smooth(rows):
    b = vec(rows)
    return PchipInterpolator(b[:, 0], b[:, 1:], axis=0, extrapolate=True)


def ang(n=120):
    return np.linspace(-pi, pi, n + 1)


def grid2(fn, xs, ys):
    return np.array([[fn(x, y) for x in xs] for y in ys])
