"""Depth order the locks in bind space, before the common drape and rescaling.
A sampling ray gives the surface required by a whole strand section. Use the
smooth majorant of those section displacements, leaving authored tips intact."""


def space_groom():
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    from mathutils import Vector

    shell = bpy.data.objects["Studio_Mantle"].data
    obstacle = BVHTree.FromPolygons(
        [tuple(v.co * 10) for v in shell.vertices],
        [tuple(f.vertices) for f in shell.polygons],
        all_triangles=False,
    )
    shifts = {}

    def adjust(group, spec):
        geo = bpy.data.objects[group].data
        pp = np.empty(len(geo.vertices) * 3, dtype="f")
        geo.vertices.foreach_get("co", pp)
        pp = pp.reshape(-1, 3) * 10.0
        k = 0
        shifts[group] = []
        for rows, sections, dir0, bias, soft in spec:
            count = rows * sections
            h = pp[k : k + count].reshape(rows, sections, 3)
            k += count
            if bias <= 0:
                continue
            gap = []
            for j, row in enumerate(h):
                d = unit(dir0)
                amounts = [0.0]
                for pt in row:
                    hit = obstacle.ray_cast(Vector(pt + d * 106), Vector(-d), 117)[0]
                    if hit is not None:
                        amounts.append(float((vec(hit) - pt) @ d) + bias)
                gap.append(max(amounts))
            f = gaussian_filter1d(maximum_filter1d(gap, int(soft * 2 + 1)), soft)
            f += gaussian_filter1d(
                maximum_filter1d(np.maximum(0.0, vec(gap) - f), 5), 1.0
            )
            layer = np.maximum(f, gap)
            shifts[group].append([round(float(layer.max()), 2), int(layer.argmax())])
            h += layer[:, None, None] * unit(dir0)
        assert k == len(pp)
        geo.vertices.foreach_set("co", (pp / 10.0).ravel())
        geo.update()

    def sequence(group, plan, rows=69, sections=17):
        geo = bpy.data.objects[group].data
        pp = np.empty(len(geo.vertices) * 3, dtype="f")
        geo.vertices.foreach_get("co", pp)
        chain = pp.reshape(-1, rows, sections, 3) * 10.0
        ir = np.array(
            [
                [i, i + 1, i + sections + 1, i + sections]
                for i in range((rows - 1) * sections)
                if (i + 1) % sections
            ],
            dtype=int,
        )

        def put(i, other, d, extra, limit):
            surface = np.vstack([chain[j].reshape(-1, 3) for j in other])
            faces = np.vstack([ir + rows * sections * k for k in range(len(other))])
            tool = BVHTree.FromPolygons(
                surface.tolist(), faces.tolist(), all_triangles=False
            )
            q = chain[i]
            adj = np.zeros(rows)
            for row, curve in enumerate(q):
                for pt in curve:
                    r = tool.ray_cast(Vector(pt + d * 92.0), Vector(-d), 104.0)[0]
                    if r is not None:
                        adj[row] = max(
                            adj[row], min(limit, float((vec(r) - pt) @ d) + extra)
                        )
            f = gaussian_filter1d(maximum_filter1d(adj, 9), 3.7)
            f += gaussian_filter1d(maximum_filter1d(np.maximum(0, adj - f), 7), 1.7)
            q += d * f[:, None, None]
            shifts.setdefault(group + " layers", []).append([i, round(f.max(), 2)])

        for i, other, sign, bias, limit in plan:
            put(i, other, unit(sign), bias, limit)
        geo.vertices.foreach_set("co", (chain / 10).ravel())
        geo.update()

    for s in [-1, 1]:
        specs = [(69, 17, (0, 0, 1), 6, 3.0) for j in range(3)]
        specs += [(69, 17, (s, 0, 0.14), 4, 2.5) for j in range(5)]
        adjust("Art_Veil" + side(s), specs)
        dz = (0, 0, 1)
        sequence(
            "Art_Veil" + side(s),
            [
                (1, [0], dz, 3.6, 21),
                (2, [1], dz, 3.2, 14),
                (3, [5], (0, 0, -1), 4.0, 42),
                (4, [5, 3], (0, 0, -1), 2.5, 23),
                (7, [5, 3], dz, 2.5, 24),
                (6, [3], (s * 0.32, 0, -1), 2.5, 21),
            ],
        )
        outer = [
            (n, r, d, b if j == 3 else 0, t) for j, (n, r, d, b, t) in enumerate(specs)
        ]
        adjust("Art_Veil" + side(s), outer)
        sequence("Art_Streak" + side(s), [(1, [0], (s, 0.05, 0.1), 3.2, 14)])
    # A braid feeds out of two anchored roots on top of the crown. Everything
    # after the anchors lies on the air side of the continuous surface.
    adjust(
        "Art_Corona",
        [(57, 17, (0, 0, -1), 0, 2.0)] * 2
        + [(151, 17, (0, 0, -1), 3, 3.0)] * 3
        + [(56, 17, (0, 0, -1), 3, 2.0)] * 2,
    )
    Path("qa/combed.json").write_text(json.dumps(shifts), "utf8")


space_groom()
