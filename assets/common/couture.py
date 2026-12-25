"""Re-usable studio helpers. +Y up +Z front. End points of closed panels must coincide."""


def tuft(g, rows, normal, attach="Head", chart="fall", twist=0, steps=40):
    return sheet(g, rows, normal, attach, steps=steps, chart=chart, twist=twist)


def sew(g, surface, us, vs, k, rig=None, reverse=False):
    g.panel(grid2(surface, us, vs), k, rig, reverse)


def profile(g, surface, us, pairs, k, rig=None, flip=False):
    g.panel([[surface(u, *pair) for u in us] for pair in pairs], k, rig, flip)


def sweep(g, p, r, k, rig=None, sections=6, normal=(0, 0, 1)):
    # Compact piping using discrete parallel transport, including bends parallel to initial normal.
    p = vec(p)
    t = unit(np.gradient(p, axis=0))
    guide = vec(normal)
    u = np.cross(guide, t[0])
    if np.linalg.norm(u) < 0.01:
        u = axes(t[0])[0]
    us = [unit(u)]
    for v in t[1:]:
        x = us[-1] - us[-1].dot(v) * v
        us.append(unit(x) if np.linalg.norm(x) > 0.001 else axes(v)[0])
    a = np.linspace(0, 2 * pi, sections + 1)[None, :, None]
    radius = np.maximum(0.045, np.broadcast_to(r, len(p)))[:, None, None]
    q = p[:, None, :] + radius * (
        vec(us)[:, None] * np.cos(a) + np.cross(t, vec(us))[:, None] * np.sin(a)
    )
    g.panel(q, k, rig)


def cord(g, control, r, k, rig=None, n=24, sections=7):
    pp, _ = arc(control, n)
    sweep(g, pp[:, :3], r if pp.shape[1] < 4 else pp[:, 3], k, rig, sections)


def bead(g, c, n, rx, ry, rz, k, rig=None, N=16):
    # Axis n is the small thickness direction.
    g.pin(c, n, rx, rz, k, rig, N, ry / rx)


def applique(g, surface, coords, k, rig=None, reverse=False):
    g.panel([[surface(*v) for v in row] for row in coords], k, rig, reverse)


def hemSkin(p, top=755, mid=612, low=420):
    # Wrap across the back without duplicate bones or over four influences.
    x, y, z = p
    a = (math.atan2(x, z + 16) * 8 / pi - 0.5) % 16
    first = int(a)
    w = a - first
    if y >= top:
        return [("Hips", 1.0)]
    q = [(1 - w, first), (w, (first + 1) % 16)]
    if y >= mid:
        t = float(ramp(top, mid, y))
        return [("Hips", 1 - t)] + [("Hem%02d_0" % idx, v * t) for v, idx in q]
    t = float(ramp(mid, low, y))
    return [
        ("Hem%02d_%d" % (idx, j), v * b)
        for v, idx in q
        for j, b in enumerate((1 - t, t))
    ]


def materialSet(swatches):
    for k, hexcode in swatches.items():
        if k.startswith("!"):
            material(k[1:], hexcode.strip("#"), metal=0.35)
        else:
            material("Cl_" + k, hexcode.strip("#"))


card = json.loads(Path("../design.json").read_text("utf8"))
materialSet(card["brief"]["palette"].get("cloth", {}))
