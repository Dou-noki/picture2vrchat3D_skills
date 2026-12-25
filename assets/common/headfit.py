"""Sample the completed portrait before grooming. Do not predict facial clearance from an old scalp."""


def head_fit():
    from mathutils.bvhtree import BVHTree
    import hashlib

    face_points = vec([v.co[:] for v in face.data.vertices]) * 10
    shell = {59, 0, 1, 15, 31, 68, 69, 17, 33, 18, 34, 20, 36, 21, 37, 22, 38}
    polys = [
        p.vertices[:]
        for p in face.data.polygons
        if int(faceIsland[p.vertices[0]]) in shell
    ]
    mesh = BVHTree.FromPolygons(face_points.tolist(), polys, all_triangles=False)
    cv = portrait_cfg["axis"] + portrait_cfg["spacing"]

    def depth(x, y):
        hit = mesh.ray_cast((float(x), float(y), 110.0), (0.0, 0.0, -1.0), 145.0)[0]
        return hit.z if hit else None

    def heights(cloud):
        dst = np.full(cloud.shape[:-1], -999.0)
        view = cloud.reshape(-1, 3)
        target = dst.ravel()
        mask = (
            (np.abs(view[:, 0]) < 90)
            & (view[:, 1] > 1020)
            & (view[:, 1] < 1224)
            & (view[:, 2] > -34)
        )
        for j in np.flatnonzero(mask):
            z = depth(*view[j, :2])
            if z != None:
                target[j] = z
        return dst

    def spans(y):
        hold = face_points[
            (np.abs(face_points[:, 1] - y) < 7) & (face_points[:, 2] > -10)
        ]
        return round(float(np.max(abs(hold[:, 0]))), 3) if len(hold) else None

    data = dict(
        restHash=hashlib.sha256(face_points.tobytes()).hexdigest(),
        eyeAxis=round(cv, 3),
        x=list(range(0, 77, 4)),
        surface={
            str(i): [
                round(v, 2) if (v := depth(x, i)) != None else None
                for x in range(0, 77, 4)
            ]
            for i in range(1040, 1211, 5)
        },
        cheek={i: spans(i) for i in (1040, 1060, 1080, 1100, 1120, 1140)},
    )
    Path("qa/face-first.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=1), "utf8"
    )

    def fit(p, guide):
        from scipy.ndimage import maximum_filter1d, gaussian_filter1d

        ctx = guide.get("fit")
        if not ctx:
            return dict()
        # Preserve the designed gaps between sheets. Fit one section along the
        # forward axis per station rather than shrink-wrapping every vertex.
        z = heights(p)
        mask = z > -300.0
        if not mask.any():
            return dict(sampled=0)
        clearance = np.where(mask, p[:, :, 2] - z, 999.0)
        gap = clearance.min(axis=1)
        lower = float(ctx.get("min", 2.2))
        upper = float(ctx.get("max", 32.0))
        gate = (gap < 500) * (ramp(1220.0, 1170.0, p[:, :, 1].mean(axis=1)))
        core = gaussian_filter1d(np.minimum(0, upper - gap) * gate, 2.4) * gate
        request = np.maximum(lower - gap, 0.0)
        delta = np.maximum(core, lower - gap)
        delta += gaussian_filter1d(maximum_filter1d(request, 7), 1.73) - request
        delta = np.maximum(delta, lower - gap)
        if np.amax(abs(delta)) > ctx.get("limit", 14):
            raise ValueError(
                "Redraw "
                + guide["id"]
                + " near the face instead of extruding its root. Peak correction "
                + str(round(float(np.max(abs(delta))), 1))
            )
        p[:, :, 2] += delta[:, None]
        return dict(
            sampled=int(np.sum(mask)),
            minBefore=round(float(np.min(clearance)), 2),
            minAfter=round(float(np.min(clearance + delta[:, None])), 2),
            shift=[round(float(delta.min()), 2), round(float(delta.max()), 2)],
        )

    return fit, data
