"""Create a new precisely directed fringe, attached to the head, with explicit roots and tips.
Each guide is (x,y,z,half-width,depth,normal-x,normal-y,normal-z) in mm.
Optional edges are sculpted independently as two [x,y,z] extra fields per row.
"""


def fringe_geometry():
    from scipy.interpolate import PchipInterpolator

    opts = (
        json.loads(Path("../design.json").read_text("utf8"))
        .get("identity", {})
        .get("hair", {})
    )
    if opts.get("mode") != "replace":
        return
    material("Fringe", tex="art/Fringe.png")

    fit, portrait = head_fit()
    dishes = {
        group: Geo("Studio_Fringe_" + group) for group in ("lining", "crown", "ink")
    }
    lanes = 16
    stats = []
    for lock in opts["locks"]:
        layer = lock.get("layer", "crown")
        h = dishes[layer]
        rows = vec(lock["path"])
        n = int(lock.get("samples", max(34, len(rows) * 8)))
        if (
            rows.ndim != 2
            or rows.shape[1] not in [8, 14]
            or len(rows) < 3
            or not np.isfinite(rows).all()
        ):
            raise ValueError(lock["id"] + " path shape")
        lengths = np.linalg.norm(np.diff(rows[:, :3], axis=0), axis=1) ** 0.84
        if np.min(lengths) < 0.002 or np.min(rows[:, 3:5]) <= 0:
            raise ValueError("Invalid points on " + lock["id"])
        path = np.r_[0, np.cumsum(lengths)]
        path /= path[-1]
        u = np.linspace(0, 1, n + 1)
        c = CubicSpline(path, rows, bc_type="natural")
        r = c(u)
        r[:, 3:5] = PchipInterpolator(path, rows[:, 3:5])(u)
        t = unit(c(u, 1)[:, :3])
        axis = unit(np.cross(r[:, 5:8], t))
        if (np.sum(axis[1:] * axis[:-1], axis=1) < -0.3).any():
            raise ValueError("Guide flipped on " + lock["id"])
        outside = unit(np.cross(t, axis))
        if rows.shape[1] == 14:
            axis = unit(r[:, 11:14] - r[:, 8:11])
        # Two-sided drawing surface. Allocate fixed physical widths to the strokes
        # at the sides; the taper may never fold the near-tip columns across one another.
        width = r[:, 3, None]
        thick = r[:, 4, None]
        line = lock.get("line", 0.51 if layer == "crown" else 0.32)
        k = np.minimum(
            0.123,
            line
            * (0.4 + 0.6 * np.sin(u * pi) ** 0.55)
            * (0.97 + 0.13 * np.sin(u * 11.0 + len(stats) * 1.7))
            / width[:, 0],
        )
        first = np.stack([-1 + k * 0, -1 + 0.46 * k, -1 + k], axis=1)
        outer = np.broadcast_to(
            np.array(
                [-0.84, -0.72, -0.55, -0.38, -0.17, 0.0, 0.21, 0.40, 0.58, 0.73, 0.849]
            ),
            (len(u), 11),
        )
        m = np.concatenate((first, outer, -first[:, ::-1]), axis=1)
        # Unequal shoulders, broad light-catching plane and edge return. Detail
        # strokes use a second guide; a stationary dark line must never float in air.
        l = (1.0 - m * m) * (
            0.77 + lock.get("ridge", 0.091) * np.cos(2.47 * m + u[:, None] * 2.1)
        )
        env = np.sin(u * pi) ** 0.8
        w = lock.get("scoop", 0.0)
        l += w * np.sin((m + u[:, None]) * 0.79 * pi) * env[:, None] * (1 - abs(m))

        def sheet_surface(m, l):
            if rows.shape[1] == 14:
                p = (
                    r[:, None, :3]
                    + np.maximum(m, 0)[:, :, None]
                    * (r[:, None, 11:14] - r[:, None, :3])
                    + np.maximum(-m, 0)[:, :, None]
                    * (r[:, None, 8:11] - r[:, None, :3])
                )
            else:
                p = r[:, None, :3] + axis[:, None, :] * (width * m)[:, :, None]
            droop = lock.get("wrap", 0.57) * (width * m) ** 2 / 202.0
            return p + outside[:, None, :] * (thick * l - droop)[:, :, None]

        p = sheet_surface(m, l)
        backx = np.broadcast_to([0.8, 0.44, 0.0, -0.44, -0.8, -1.0], (len(u), 6))
        rear = sheet_surface(
            backx, (-0.287 - 0.21 * u[:, None]) * (1.0 - backx * backx)
        )
        p = np.concatenate([p, rear], axis=1)
        profileUV = [
            0,
            0.014,
            0.027,
            0.089,
            0.153,
            0.235,
            0.319,
            0.412,
            0.5,
            0.607,
            0.703,
            0.785,
            0.857,
            0.914,
            0.973,
            0.986,
            1.0,
            0.86,
            0.69,
            0.5,
            0.28,
            0.097,
            0.0,
        ]
        xx = np.asarray(profileUV)[None, :]
        # Move a whole transverse section smoothly to clear the ears / sides of the head.
        # Do not compress the linework or the thickness of the folded card.
        if "relief" in lock:
            profile = vec(lock["relief"])
            if (
                profile.ndim != 2
                or profile.shape[1] != 4
                or profile[0, 0] != 0
                or profile[-1, 0] != 1
                or not np.isfinite(profile).all()
                or np.max(np.linalg.norm(profile[:, 1:], axis=1)) > 18
            ):
                raise ValueError("Check relief path on " + lock["id"])
            p += PchipInterpolator(profile[:, 0], profile[:, 1:])(u)[:, None, :]
        fitted = fit(p, lock)
        # The shared shine band can cross hair cards with different arc lengths.
        strip = lock.get("band", 1)
        v = u
        if "shine" in lock:
            j = np.argmin(abs(r[:, 1] - lock["shine"]))
            v = PchipInterpolator([0, np.clip(j / n, 0.07, 0.92), 1], [0, 0.403, 1])(u)
        # Keep the main sheen in registration. Inlay and tip cards may shift it.
        v = np.clip(
            0.004
            + 0.992 * v[:, None]
            + 0.0045 * np.sin(xx * 4.12 + strip) * np.sin(u * pi)[:, None]
            + lock.get("shift", 0.0),
            0.004,
            0.996,
        )
        uv = np.stack(
            [np.broadcast_to((strip + 0.016 + 0.968 * xx) / lanes, v.shape), v], axis=-1
        )
        bone = lock.get("bone", "Head")
        start = len(h.p)
        h.grid(p, "Fringe", bone, True, uv)
        # Add low-weight motion only at the free tip. Keep parting seams in head space.
        if "swing" in lock:
            joint, amount = lock["swing"]
            indices = h.weights[bone, 1]
            del indices[-p.shape[0] * p.shape[1] :]
            for row, x in enumerate(u):
                shift = round(float(amount * ramp(0.32, 1.0, x)), 5)
                idx = start + row * p.shape[1]
                for name, amt in ((joint, shift), (bone, 1 - shift)):
                    if amt:
                        h.weights.setdefault((name, round(amt, 5)), []).extend(
                            range(idx, idx + p.shape[1])
                        )
        stats.append(
            dict(
                layer=layer,
                fit=fitted,
                name=lock["id"],
                root=r[0, :3].round(2).tolist(),
                tip=r[-1, :3].round(2).tolist(),
                vertices=int(p.size / 3),
            )
        )
    for key, h in dishes.items():
        if h.p:
            obj = h.finish()
            obj["reference"] = opts["part"]
    Path("qa/fringe.json").write_text(
        json.dumps(
            dict(restHash=portrait["restHash"], locks=stats),
            ensure_ascii=False,
            indent=1,
        ),
        "utf8",
    )


fringe_geometry()
