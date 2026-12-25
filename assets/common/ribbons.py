def sheet(
    dst,
    rows,
    guide,
    bone="Head",
    flatten=0.32,
    twist=0,
    steps=32,
    chart="plain",
    bytime=False,
):
    p, t = arc(rows, steps)
    u = unit(np.cross(guide, t))
    v = np.cross(t, u)
    a = np.linspace(0, twist, steps + 1)[:, None]
    u, v = u * np.cos(a) + v * np.sin(a), -u * np.sin(a) + v * np.cos(a)
    # A broad, nearly flat painted plane and two slim bevels. No round tube profile.
    q = vec(
        [
            [-1, -0.05],
            [-0.96, 0.16],
            [-0.77, 0.52],
            [-0.42, 0.8],
            [-0.1, 0.94],
            [0.29, 0.89],
            [0.73, 0.65],
            [0.95, 0.21],
            [1, -0.05],
            [0.8, -0.31],
            [0.39, -0.49],
            [-0.19, -0.56],
            [-0.77, -0.33],
            [-1, -0.05],
        ]
    )
    w = np.maximum(0.034, p[:, 3])[:, None, None]
    h = np.maximum(0.025, p[:, 4])[:, None, None] if p.shape[1] > 4 else w * flatten
    pt = (
        p[:, None, :3]
        + w * u[:, None, :] * q[None, :, 0:1]
        + h * v[:, None, :] * q[None, :, 1:2]
    )
    time = np.linspace(0, 1, steps + 1)

    x = (q[:, 0][None, :] + 1.0) * 0.5
    y = time[:, None] + x * 0.0
    lane = {"plain": 4, "under": 0, "fall": 11, "leaf": 10}.get(chart, 5)
    tex = np.stack(
        [np.broadcast_to((lane + 0.025 + 0.95 * x) / 16.0, y.shape), 0.004 + 0.991 * y],
        axis=-1,
    )
    dst.grid(pt, "Fringe", bone, False, tex)
