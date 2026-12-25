"""Apply one continuous deformation to the actual face shell and all its linked elements."""


def adapt_portrait():
    keys = face.data.shape_keys.key_blocks
    assert [k.name for k in keys] == reference["keys"]
    cfg0 = spec["identity"]["face"]
    basis = read(keys[0]).astype(float).reshape(-1, 3) * 10.0
    X, Y, Z = basis.T
    profile = vec(cfg0["section"])
    if (
        profile.shape[1] != 4
        or np.min(np.diff(profile[:, 0])) <= 0
        or np.min(profile[:, 1]) <= 0
        or np.min(np.diff(profile[:, 0] + profile[:, 2])) <= 0
    ):
        raise ValueError("Check contour section heights")
    cut = PchipInterpolator(profile[:, 0], profile[:, 1:])(
        np.clip(Y, profile[0, 0], profile[-1, 0])
    )
    cheek = ramp(-63, -9, Z)
    ears = np.isin(faceIsland, [0, 1])
    width = 1.0 + (cut[:, 0] - 1.0) * cheek * ramp(1, 15, abs(X))
    lift = cut[:, 1] * cheek
    depth = cut[:, 2] * ramp(-18, 16, Z)
    # Anchor all lids, glints and pupils to the same field. Shadow and blush
    # sheets live inside the head at rest, so evaluate those in their active state.
    zone = (
        ramp(1069, 1081, Y)
        * ramp(1127, 1114, Y)
        * ramp(2.0, 13.0, abs(X))
        * ramp(71, 56, abs(X))
        * ramp(-47, -15, Z)
    )
    brow = np.isin(faceIsland, [15, 31])
    zone[brow] = 0
    makeup = np.isin(faceIsland, [80, 81, 82])
    axis = cfg0["axis"]
    eyeY = cfg0["eyeY"]
    sx, sy = cfg0["aperture"]
    dx, dy = cfg0["spacing"], cfg0["lift"]

    def deform(a):
        p = a.copy()
        x, y, z = a.T
        s = np.sign(x)
        p[:, 0] *= width
        p[:, 1] += lift
        p[:, 2] += depth
        w = zone.copy()
        w[makeup] = (
            ramp(1069, 1081, y)
            * ramp(1127, 1114, y)
            * ramp(2.0, 13.0, abs(x))
            * ramp(71, 56, abs(x))
            * ramp(-47, -15, z)
        )[makeup]
        w[brow] = 0.87
        p[:, 0] += w * ((sx - 1.0) * (x - axis * s) + s * dx)
        p[:, 1] += w * ((sy - 1.0) * (y - eyeY) + dy + cfg0["tilt"] * (abs(x) - axis))
        p[:, 1] += brow * (
            cfg0["browRise"]
            + cfg0["browArch"] * np.exp(-(((abs(x) - 34.0) / 13.0) ** 2))
        )
        p[:, 2] += w * cfg0["forward"]
        p[ears] = a[ears]
        return p

    res = deform(basis)
    tri = np.array([t.vertices[:] for t in face.data.loop_triangles])
    tri = tri[
        (Y[tri].max(axis=1) < 1075)
        & (Z[tri].min(axis=1) > -15)
        & (faceIsland[tri[:, 0]] == 59)
    ]

    def normals(p):
        a, b, c = p[tri].transpose(1, 0, 2)
        return np.cross(b - a, c - a)

    if np.any((normals(res) * normals(basis)).sum(axis=1) < 0):
        raise ValueError("Reversed jaw facets. Review contour section.")
    convert = lambda p: np.ascontiguousarray(0.1 * p, dtype="f").ravel()
    face.data.vertices.foreach_set("co", convert(res))
    for key in keys:
        a = read(key).reshape(-1, 3).astype(float) * 10.0
        key.data.foreach_set("co", convert(deform(a)))
    face.data.update()
    Path("qa/portrait.json").write_text(
        json.dumps(
            dict(
                reference=reference["character"],
                keys=[k.name for k in keys],
                vertices=len(basis),
                maxChangeMm=float(np.max(np.linalg.norm(res - basis, axis=1))),
                uvSha256=reference["uvSha256"],
                sourceSha256=hashlib.sha256(
                    Path("native.blend").read_bytes()
                ).hexdigest(),
            ),
            ensure_ascii=False,
            indent=2,
        ),
        "utf8",
    )


adapt_portrait()
