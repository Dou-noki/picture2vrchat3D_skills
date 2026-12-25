"""Drape a woven band over the built hair volume in author space, before proportioning.
Use after modelling the hair but before adding any pins or plaits to that volume.
"""


def groom_envelope(bundle, extra=("Studio_Fringe_",)):
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d

    pts = vec(bundle.p).tolist()
    tris = [f for f in bundle.f if max(pts[j][1] for j in f) > 960]
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.name.startswith(extra):
            continue
        k = len(pts)
        pts.extend((vec([v.co[:] for v in o.data.vertices]) * 10).tolist())
        tris.extend([[j + k for j in f.vertices] for f in o.data.polygons])
    bvh = BVHTree.FromPolygons(pts, tris, all_triangles=False)

    def drape(
        path, origin=(0.0, -50.0), offset=9.55, probe=6.0, span=180.0, group="band"
    ):
        path = vec(path).copy()
        axis = path.copy()
        axis[:, 0] = origin[0]
        axis[:, 2] = origin[1]
        outward = unit(path - axis)
        samples = []
        for base, n, goal in zip(axis, outward, path):
            values = []
            for d in (-probe, 0, probe):
                hit = bvh.ray_cast(base + span * n + (0.0, d, 0.0), -n, span)[0]
                if hit is not None:
                    values.append(float((vec(hit) - base) @ n))
            if len(values) < 1:
                raise ValueError("No hair under " + group + " at " + str(base))
            samples.append(max(values))
        samples = vec(samples)
        support = gaussian_filter1d(maximum_filter1d(samples, 5), 2.1)
        lift = np.maximum(support + offset, samples + offset * 0.80)
        # The ends disappear under ties. Keep the rest of the weave visible over ridges.
        t = np.linspace(0, 1, len(path))
        lift -= offset * 0.92 * (1 - ramp(0.0, 0.09, t)) + offset * 0.51 * ramp(
            0.949, 1.0, t
        )
        path = axis + lift[:, None] * outward
        clearance = (lift - samples)[(t > 0.12) & (t < 0.88)]
        Path("qa/" + group + ".json").write_text(
            json.dumps(
                dict(
                    path=path.round(2).tolist(),
                    centerMin=round(float(np.min(clearance)), 2),
                    centerMax=round(float(np.max(clearance)), 2),
                ),
                indent=1,
            ),
            "utf8",
        )
        return path, unit(np.gradient(path, axis=0)), outward

    return drape


def continuous_fall(
    rows, sections=14, per_section=16, rig=None, cascades=None, comb=None
):
    """Shared hair shell with joined crown rings. Each row: v, height, half-width,
    depth radius, part offset, depth centre, half-angle, temple drop.
    Keep the cap single-valued down to the nape. A feathered edge releases the curls."""
    h = Geo("Studio_Mantle")
    a = vec(rows)
    assert np.all(np.diff(a[:, 0]) > 0)
    v = np.linspace(0, 0.64 if cascades else 1, 115)[:, None]
    u = np.linspace(-1, 1, sections * per_section + 1)[None, :]
    cv = CubicSpline(a[:, 0], a[:, 1:], bc_type="natural")
    y, rx, rz, cx, cz, span, drop = [cv(v)[:, :, i] for i in range(7)]
    # All bands meet on shared vertices, including the centre. Use the same
    # continuously differentiable weights on both sides of the centreline.
    th = u * span
    edges = ramp(0.895, 1.0, abs(u))
    w = (u + 1) * sections * 0.5
    sgn = np.tanh(u * 4)
    axisShift = np.sin(pi * v) * (
        0.029 * np.sin(3.4 * u + 7 * v) + 0.022 * np.cos(9 * u - 5 * v)
    )
    th = th + axisShift
    depth = (1.0 - np.cos(2 * pi * w)) * 0.5
    fold = (1.06 + 0.42 * np.cos(15 * u + 1.2)) * (0.35 + depth) * ramp(
        0.04, 0.22, v
    ) + depth * 6.2 * ramp(0.37, 0.86, v)
    fold = fold - edges * (11.0 + 4.0 * np.sin(pi * v)) * ramp(0.04, 0.24, v)
    # Shape the silhouette and vary the lengths on a continuous lower edge.
    release = np.zeros_like(v) if cascades else ramp(0.59, 1.0, v)
    angle = th + release * (0.04 * np.sin(9 * u - 6 * v) + 0.017 * np.cos(15 * u)) * (
        1.0 - edges
    )
    bend = ramp(0.42, 0.92, v)
    x = cx + (rx + fold) * np.sin(angle) + bend * (3 * np.sin(u * 9 + v * 11))
    z = cz - (rz + fold) * np.cos(angle)
    y = (
        y
        + drop * u * u
        + release
        * (
            43.0 * (1 - depth) ** 1.93
            + 21 * np.sin(u * 11 + 0.4)
            + 11 * np.cos(27 * u)
            + 13 * np.cos(9 * u)
        )
    )
    z += release * 2.5 * np.sin(15 * u)
    y += fold * 0.59 * (1 - ramp(0.07, 0.28, v))
    shell = np.stack((x, y, z), axis=-1)
    tex = np.stack(np.broadcast_arrays(0.5 + 0.496 * u, 0.004 + 0.992 * v), -1)
    h.grid(shell, "Crown", "Head", False, tex)
    if cascades:
        # Continue the last ring as independent flowing strokes. The first row is
        # shared by index, so nothing can pucker or emerge through the crown.
        from scipy.interpolate import PchipInterpolator
        import math

        N = per_section
        assert len(cascades) == sections
        tip_turns = []
        for i, tail in enumerate(cascades):
            band = slice(i * N, (i + 1) * N + 1)
            root = shell[-1, band]
            c0 = root[N // 2]
            v0 = unit(c0 - shell[-2, band][N // 2])
            trows, norm, twist = tail
            r0 = np.linalg.norm(root[-1] - root[0]) * 0.5
            guides = vec([[*c0, r0, 3.2], *trows])
            lengths = np.r_[
                0, np.cumsum(np.linalg.norm(np.diff(guides[:, :3], axis=0), axis=1))
            ]
            curve = CubicSpline(lengths, guides[:, :3], bc_type=((1, v0), "natural"))
            q = np.linspace(0, lengths[-1], 106)
            path = curve(q)
            tan = unit(curve(q, 1))
            tip_turns.append(
                round(
                    float(
                        np.max(
                            np.degrees(
                                np.arccos(
                                    np.clip((tan[:-1] * tan[1:]).sum(axis=1), -1, 1)
                                )
                            )
                        )
                    ),
                    3,
                )
            )
            along = q[:, None]
            width, ridge = PchipInterpolator(lengths, guides[:, 3:])(q).T
            across = unit(root[-1] - root[0])
            out = unit(np.cross(across, v0))
            nr = unit(out + (unit(norm) - out) * ramp(3.0, 119.0, along))
            axis = unit(np.cross(tan, nr))
            depth = unit(np.cross(axis, tan))
            rot = twist * ramp(11.0, lengths[-1], along)
            axis, depth = (
                axis * np.cos(rot) + depth * np.sin(rot),
                depth * np.cos(rot) - axis * np.sin(rot),
            )
            tx = np.linspace(-1, 1, N + 1)[None, :, None]
            rows = (
                path[:, None, :]
                + axis[:, None, :] * width[:, None, None] * tx
                + depth[:, None, :] * ridge[:, None, None] * (1 - tx * tx)
            )
            # Blend the full measured root section including curvature over the first 8 cm.
            u0 = unit(root - shell[-2, band])
            straight = root[None, :, :] + u0[None, :, :] * along[:, None, :]
            rows = rows + (straight - rows) * (1.0 - ramp(0.0, 74.0, along))[:, None, :]
            if comb:
                # Common sections across the entire row keep neighbours in order while
                # the nape fans out. Release them into the individual curls with C1 ends.
                def comb_row(guide):
                    yy, row, rib, gap = guide
                    param = np.linspace(-1.0, 1.0, sections + 1)
                    knots = vec(row)
                    coords = np.linspace(-1.0, 1.0, N * sections + 1)[band]
                    nu = np.linspace(-1.0, 1.0, N + 1)
                    spl = CubicSpline(param, knots, bc_type="natural")
                    centers = spl(coords)
                    dirs = unit(spl(coords, 1))
                    across = dirs * nu[:, None]
                    centers += (
                        rib
                        * (1.0 - nu**2)[:, None]
                        * np.stack((dirs[:, 1], -dirs[:, 0]), -1)
                        - gap * across
                    )
                    return np.stack(
                        [centers[:, 0], np.full(N + 1, yy), centers[:, 1]], axis=-1
                    )

                stop = comb["release"]
                idx = int(np.where(path[:, 1] < stop)[0][0])
                start = rows[0]
                length0 = c0[1] - path[idx, 1]
                ring = [start, *[comb_row(v) for v in comb["rings"]], rows[idx]]
                bottom = np.gradient(rows, axis=0)[idx]
                t1 = bottom / max(0.9, -bottom[N // 2, 1])
                t0 = u0 / np.maximum(0.25, -u0[:, 1:2])
                keys = [0, *[c0[1] - v[0] for v in comb["rings"]], length0]
                from scipy.interpolate import CubicHermiteSpline

                slope = np.gradient(vec(ring), keys, axis=0)
                # A hairline separation in the surface tangent plane. Neighbouring strips
                # must not cross within the first triangle row, even with unequal UV spacing.
                slope[0] = (
                    t0
                    - 0.014
                    * unit(np.gradient(root, axis=0))
                    * np.linspace(-1.0, 1.0, N + 1)[:, None]
                )
                slope[-1] = t1
                slope[1] = (ring[2] - ring[0]) / (keys[2] - keys[0])
                slope[-2] = (
                    0.88 * (ring[-2] - ring[-3]) / (keys[-2] - keys[-3])
                    + 0.12 * slope[-2]
                )
                interp = CubicHermiteSpline(keys, vec(ring), slope, axis=0)
                rows[:idx] = interp(L(0.0, length0, idx + 1)[:-1])
            # Clamp transverse texture to the same UV lane even around curls.
            uf = tex[-1, band, 0][None, :]
            vf = 0.004 + 0.992 * (v[-1, 0] + (1 - v[-1, 0]) * along / lengths[-1])
            uvs = np.stack(np.broadcast_arrays(uf, vf), -1)
            top = np.arange(N + 1) + (len(shell) - 1) * shell.shape[1] + i * N
            for row, uv in zip(rows[1:], uvs[1:]):
                lower = np.arange(N + 1) + len(h.p)
                h.p.extend(row)
                h.uv.extend(uv)
                h.f.extend(
                    np.stack(
                        (top[:-1], top[1:], lower[1:], lower[:-1]), axis=1
                    ).tolist()
                )
                h.mat.extend([0] * N)
                top = lower
    h.weights = {}
    for i, (xx, yy, zz) in enumerate(h.p):
        side_mix = float(ramp(-28, 28, xx))
        weights_here = {}
        for side_name, scale in [("L", side_mix), ("R", 1 - side_mix)]:
            key = rig(side_name) if rig is not None else "Head"
            for bone, amount in weights(key, yy):
                weights_here[bone] = weights_here.get(bone, 0) + amount * scale
        for name, wgt in weights_here.items():
            if wgt > 0.00001:
                h.weights.setdefault((name, round(float(wgt), 6)), []).append(i)
    h.finish()
    xyz = shell
    along = unit(np.diff(xyz, axis=0))
    cross = unit(np.diff(xyz, axis=1))
    normal = unit(np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0)))

    def worst(d, axis):
        q = np.sum(
            np.take(d, range(1, d.shape[axis]), axis=axis)
            * np.take(d, range(0, d.shape[axis] - 1), axis=axis),
            axis=-1,
        )
        return round(float(np.degrees(np.arccos(np.clip(q.min(), -1, 1)))), 2)

    report = dict(
        meridianTurn=worst(along, 0),
        sideTurn=worst(cross[:77], 1),
        normalTurn=worst(normal[:74], 0),
        rows=int(shell.shape[0]),
        columns=int(shell.shape[1]),
    )
    if cascades:
        report["tailTurns"] = tip_turns
    Path("qa/cap.json").write_text(json.dumps(report, indent=1), "utf8")
    if max(report["meridianTurn"], report["normalTurn"]) > 64:
        raise ValueError("Check crown continuity " + str(report))
    return h
