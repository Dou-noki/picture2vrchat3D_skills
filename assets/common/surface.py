# Parametric sweeps. All authoring positions and profile radii are in mm.
def vec(x):
    return np.asarray(x, dtype=float)


def unit(v):
    v = vec(v)
    return v / np.maximum(1.0e-9, np.linalg.norm(v, axis=-1, keepdims=True))


def axes(n):
    n = unit(n)
    u = unit(np.cross((0, 1, 0) if abs(n[1]) < 0.99 else (0, 0, 1), n))
    return u, np.cross(n, u), n


def arc(rows, steps):
    rows = vec(rows)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1) ** 0.8)]
    x = np.linspace(0, d[-1], steps + 1)
    cv = CubicSpline(d, rows, bc_type="natural")
    return cv(x), unit(cv(x, 1)[:, :3])


def weights(key, t):
    if isinstance(key, str):
        return [(key, 1)]
    n, baseY, heights = key
    f = np.interp(t, baseY, heights)
    i = int(f)
    return [
        (n + str(b) if b >= 0 else "Head", w)
        for b, w in [(i - 1, 1 - f + i), (i, f - i)]
        if w > 0.0001
    ]


class Geo:
    def __init__(self, name):
        self.name = name
        self.p = []
        self.uv = []
        self.f = []
        self.weights = {}
        self.slots = {}
        self.mat = []

    def grid(self, pt, mat, bone="Head", reverse=False, uv=None, driver=None):
        pt = vec(pt)
        h, w, _ = pt.shape
        offsets = np.arange(w)[None, :] + np.arange(h)[:, None] * w + len(self.p)
        self.p.extend(pt.reshape(-1, 3))
        if uv is None:
            uv = np.stack(
                np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)), axis=-1
            )
        self.uv.extend(uv.reshape(-1, 2))
        ii = offsets[:-1, :-1].ravel()
        ind = np.stack((ii, ii + 1, ii + w + 1, ii + w), axis=1)
        self.f.extend((ind[:, ::-1] if reverse else ind).tolist())
        self.mat.extend([self.slots.setdefault(mat, len(self.slots))] * len(ind))
        if driver is None:
            driver = pt[:, :, 1].mean(axis=1)
        for row, t in zip(offsets, driver):
            for name, value in weights(bone, t):
                self.weights.setdefault((name, round(value, 5)), []).extend(
                    row.tolist()
                )

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata((vec(self.p) / 10).tolist(), [], self.f)
        for key in self.slots:
            me.materials.append(bpy.data.materials[key])
        me.polygons.foreach_set("use_smooth", np.ones(len(self.mat), bool))
        me.polygons.foreach_set("material_index", np.array(self.mat, dtype=np.int32))
        uv = me.uv_layers.new(name="Ribbon")
        loops = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get("vertex_index", loops)
        coords = np.array(self.uv, np.float32)[loops]
        coords[:, 1] = 1 - coords[:, 1]
        uv.data.foreach_set("uv", coords.ravel())
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.collection.objects.link(ob)
        ob.parent = arm
        mod = ob.modifiers.new("Art", "ARMATURE")
        mod.object = arm
        for (name, w), inds in self.weights.items():
            assert name in arm.data.bones, name
            group = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
            group.add(inds, w, "REPLACE")
        print(self.name, len(self.p), len(self.f))
        return ob

    def path(
        self,
        rows,
        mat,
        steps=20,
        res=10,
        guide=(0, 0, 1),
        bone="Head",
        flatten=1.0,
        tipUV=0,
        twist=0,
        full=False,
    ):
        p, t = arc(rows, steps)
        u = unit(np.cross(guide, t))
        v = np.cross(t, u)
        if twist:
            a = np.linspace(0, twist, steps + 1)[:, None]
            u, v = np.cos(a) * u + np.sin(a) * v, np.cos(a) * v - np.sin(a) * u
        if full:  # width direction specified in place of normal
            u, v = v, -u
        a = np.linspace(-pi / 2, 1.5 * pi, res + 1)[None, :, None]
        r = np.maximum(p[:, 3], 0.035)[:, None, None]
        h = np.maximum(p[:, 4], 0.035)[:, None, None] if p.shape[1] > 4 else r * flatten
        q = (
            p[:, None, :3]
            + r * u[:, None, :] * np.cos(a)
            + h * v[:, None, :] * np.sin(a)
        )
        self.grid(q, mat, bone, driver=np.linspace(0, 1, steps + 1) if tipUV else None)
        return q

    def rim(self, c, n, profile, mat, num=56, bone="Head", oval=1):
        u, v, n = axes(n)
        a = np.linspace(0, 2 * pi, num + 1)[None, :, None]
        w = np.cos(a) * u + np.sin(a) * v * oval
        p = vec(profile)
        self.grid(vec(c) + w * p[:, 0, None, None] + n * p[:, 1, None, None], mat, bone)

    def pipe(self, c, n, r, z, b, mat, num=56, bone="Head"):
        self.rim(
            c,
            n,
            [(r + b * cos(a), z + b * sin(a)) for a in np.linspace(0, 2 * pi, 11)],
            mat,
            num,
            bone,
        )

    def sphere(self, c, n, r, h, mat, num=18, bone="Head", oval=1):
        self.rim(
            c,
            n,
            [(r * cos(a), h * sin(a)) for a in np.linspace(-1.565, 1.565, 13)],
            mat,
            num,
            bone,
            oval,
        )

    def star(
        self, c, n, r, d, mat, a=0, roundness=0.165, inner=0.53, num=5, bone="Head"
    ):
        u, v, n = axes(n)
        points = [
            (u * cos(th) + v * sin(th)) * (inner if i % 2 else 1.0)
            for i, th in enumerate(np.arange(num * 2) * pi / num + pi / 2 + a)
        ]
        fillet = []
        for j, b in enumerate(points):
            l = roundness * (0.74 if j % 2 else 1.1)
            prev = b * (1 - l) + points[j - 1] * l
            nxt = b * (1 - l) + points[(j + 1) % (2 * num)] * l
            fillet.extend(
                [
                    (1 - x) ** 2 * prev + 2 * x * (1 - x) * b + x * x * nxt
                    for x in np.linspace(0, 1, 5)
                ]
            )
        edge = vec(fillet + [fillet[0]])
        self.grid(
            [
                vec(c) + edge * r * rad + n * d * z
                for rad, z in [
                    (0.004, -0.04),
                    (0.95, 0),
                    (1, 0.12),
                    (1, 0.58),
                    (0.97, 0.83),
                    (0.9, 0.95),
                    (0.72, 1),
                    (0.006, 1.04),
                ]
            ],
            mat,
            bone,
        )


def palette(items):
    for name, col in items.items():
        material(
            "Art" + name,
            col,
            metal=0.27 if name in ["Brass", "Artg", "Gilt", "Ice"] else 0,
        )
