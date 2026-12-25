"""Procedural rig and skin sections. Pivots, garment seams and digit axes share one coordinate frame."""

arm = bpy.data.objects.new("Avatar", bpy.data.armatures.new("Humanoid"))
bpy.context.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
edit = arm.data.edit_bones


def segment(n, a, b, parent=None):
    t = edit.new(n)
    t.head = Vector(a) / 10
    t.tail = Vector(b) / 10
    if parent:
        t.parent = edit[parent]


def chain(key, points, parent):
    for j, (a, b) in enumerate(zip(points, points[1:])):
        n = key + str(j)
        segment(n, a, b, parent)
        parent = n


segment("Hips", (0, 649, -17), (0, 732, -17))
segment("Spine", (0, 732, -17), (0, 815, -20), "Hips")
segment("Chest", (0, 815, -20), (0, 961, -38), "Spine")
segment("Neck", (0, 961, -38), (0, 1037, -36), "Chest")
anchors = json.loads(Path("native.json").read_text("utf8"))["anchors"]
segment("Head", *anchors["Head"], "Neck")
digits = {
    "Index": (507, -18, 26, 20, 15, 6.22),
    "Middle": (509, -31.6, 28, 21, 16, 6.32),
    "Ring": (507, -45, 26, 19, 15, 5.94),
    "Little": (504, -57.5, 20, 16, 13.5, 5.18),
}


def digit_path(label, s):
    if label == "Thumb":
        return np.array(
            [
                [467 * s, 973, -21],
                [482 * s, 968, -7],
                [497 * s, 966.5, -0.7],
                [514 * s, 965, 4.0],
            ]
        )
    x, z, i, j, k, r = digits[label]
    return np.array(
        [
            [t * s, y, z]
            for t, y in [
                (x, 976.6),
                (x + i, 976.1),
                (x + i + j, 975.0),
                (x + i + j + k, 973.6),
            ]
        ]
    )


for s in [-1, 1]:
    k = side(s)
    q = "." + k
    segment("Shoulder" + q, (27 * s, 969, -38), (103 * s, 977, -38), "Chest")
    segment("UpperArm" + q, (103 * s, 977, -38), (280 * s, 977, -38), "Shoulder" + q)
    segment("LowerArm" + q, (280 * s, 977, -38), (456 * s, 977, -38), "UpperArm" + q)
    segment("Hand" + q, (456 * s, 977, -38), (505 * s, 977, -38), "LowerArm" + q)
    for fi in [*digits, "Thumb"]:
        prev = "Hand" + q
        pts = digit_path(fi, s)
        for j, ph in enumerate(["Proximal", "Intermediate", "Distal"]):
            key = fi + ph + q
            segment(key, pts[j], pts[j + 1], prev)
            prev = key
    segment("UpperLeg" + q, (56 * s, 649, -17), (59 * s, 348, -10), "Hips")
    segment("LowerLeg" + q, (59 * s, 348, -10), (55 * s, 64, -27), "UpperLeg" + q)
    segment("Foot" + q, (55 * s, 64, -27), (55 * s, 26, 71), "LowerLeg" + q)
    segment("Toe" + q, (55 * s, 26, 71), (55 * s, 26, 109), "Foot" + q)
    eyeBone = "LeftEye" if s > 0 else "RightEye"
    ocular = vec(anchors[eyeBone]) + vec(
        [s * portrait_cfg["spacing"], portrait_cfg["lift"], portrait_cfg["forward"]]
    )
    segment(eyeBone, *ocular, "Head")
    chain(
        "ArtBack" + k,
        [
            (s * 49, 1185, -119),
            (s * 59, 1083, -134),
            (s * 64, 987, -137),
            (s * 87, 866, -134),
            (s * 72, 760, -104),
        ],
        "Head",
    )
    chain(
        "ArtFront" + k,
        [
            (s * 82, 1110, 16),
            (s * 83, 1044, 28),
            (s * 89, 971, 44),
            (s * 117, 882, 55),
            (s * 105, 791, 59),
        ],
        "Head",
    )
    chain(
        "ArtBow" + k,
        [(s * 99, 1106, -62), (s * 118, 1064, -74), (s * 132, 1017, -72)],
        "Head",
    )
    if spec["style"] == "Gemini":
        chain("Pinna" + k, [(s * 76, 1183, -48), (s * 104, 1276, -55)], "Head")
segment("Hair_front", (0, 1201, 17), (0, 1110, 47), "Head")
for s in [-1, 1]:
    segment("Hair_front_" + side(s), (s * 38, 1191, 19), (s * 51, 1096, 38), "Head")
for j in range(16):
    a = (j + 0.5) * pi / 8
    chain(
        "Hem%02d_" % j,
        [
            (85 * sin(a), 742, -9 + 67 * cos(a)),
            (146 * sin(a), 637, -14 + 103 * cos(a)),
            (175 * sin(a), 530, -20 + 135 * cos(a)),
        ],
        "Hips",
    )
if spec["style"] == "Gemini":
    chain(
        "Comet",
        [
            (0, 563, -84),
            (0, 466, -93),
            (-16, 421, -161),
            (-57, 385, -242),
            (-134, 330, -269),
            (-232, 266, -242),
            (-253, 174, -176),
            (-231, 111, -112),
            (-165, 83, -80),
        ],
        "Hips",
    )
chain("ArtLoop", [(0, 1230, -25), (-8, 1277, -23), (37, 1264, -25)], "Head")
bpy.ops.object.mode_set(mode="OBJECT")
arm.select_set(False)
material("Skin", portrait_cfg["complexion"])
material("Nail", "ffbdbe")
material("Cup", "f4b4ac")
material("Line", "d99189")


def anatomy():
    g = Garment("Skin")

    # Only visible limbs are modeled under a closed garment.
    def neck(pt):
        y = pt[1]
        if y > 1000:
            return joint("Neck", "Head", ramp(1016, 1068, y))
        return joint("Chest", "Neck", ramp(981, 1001, y))

    def tube(rows, nn, rig):
        y, x, z, w, b = PchipInterpolator(np.arange(len(rows)), vec(rows))(
            np.linspace(0, len(rows) - 1, len(rows) * 4)
        ).T
        angs = ang(nn)[None, :]
        pts = np.stack(
            (
                x[:, None] + w[:, None] * np.sin(angs),
                y[:, None] + 0 * angs,
                z[:, None] + b[:, None] * np.cos(angs),
            ),
            2,
        )
        g.grid(pts, "Skin", rig)

    rows = [
        [983, 0, -35, 32, 29],
        [999, 0, -34, 27, 26],
        [1014, 0, -33, 23.5, 24],
        [1035, 0, -32, 22.5, 24],
        [1062, 0, -35, 28, 28],
        [1073, 0, -36, 25, 24],
    ]
    if cfg["openShoulders"]:
        rows = [
            [714, 0, -7, 76, 52],
            [756, 0, -3, 72, 51],
            [780, 0, -3, 69, 52],
            [817, 0, -2, 72, 51],
            [870, 0, -4, 75, 52],
            [896, 0, -7, 79, 59],
            [929, 0, -14, 80, 57],
            [945, 0, -21, 86, 48],
            [964, 0, -27, 92, 38],
            [980, 0, -32, 97, 32],
            [992, 0, -35, 91, 28],
            [1001, 0, -34, 69, 24],
            [1006, 0, -34, 42, 23],
        ] + rows[2:]
        if not cfg["waist"]:
            rows = rows[6:]

    def torso(p):
        x, y, z = p
        if abs(x) > 49 and y > 931:
            return joint("Chest", "UpperArm." + side(x), ramp(56, 119, abs(x)) * 0.65)
        return trunk(p) if y < 974 else neck(p)

    tube(rows, 64, torso)
    for s in [-1, 1]:
        k = "." + side(s)

        def leg(p, k=k, s=s):
            y = p[1]
            return (
                joint("LowerLeg" + k, "UpperLeg" + k, ramp(308, 383, y))
                if y > 113
                else foot(s)(p)
            )

        lv = [
            [99, 55, -26, 18, 20],
            [137, 56, -25, 20, 21],
            [176, 57, -26, 24, 26],
            [235, 59, -25, 30, 31.6],
            [263, 61, -22, 31, 32],
            [305, 61, -16, 29, 29],
            [334, 59, -12, 29, 30],
            [350, 58, -9, 30, 32],
            [368, 59, -10, 31, 32],
            [426, 59, -11, 39, 40],
            [492, 59, -16, 46, 49],
            [550, 58, -16, 49, 52],
            [582, 57, -17, 48, 52],
            [604, 56, -19, 45, 49],
            [637, 55, -18, 42, 45],
        ]
        if not cfg["legs"]:
            lv = lv[:6]
        tube([[y, x * s, z, w, b] for y, x, z, w, b in lv], 44, leg)

        def hand(p, k=k):
            return joint("LowerArm" + k, "Hand" + k, ramp(424, 465, abs(p[0])))

        def wrist(x, k=k, s=s, hand=hand):
            t = x[0] * s
            if t < 145:
                return joint("Chest", "UpperArm" + k, ramp(57, 129, t))
            return limb(s)(x) if t < 290 else hand(x)

        def ellipse(rows):
            x, y, z, w, b = PchipInterpolator(np.arange(len(rows)), vec(rows))(
                np.linspace(0, len(rows) - 1, len(rows) * 4)
            ).T
            a = ang(44)[None, :]
            coords = np.stack(
                [
                    s * x[:, None] + 0 * a,
                    y[:, None] + w[:, None] * np.cos(a),
                    z[:, None] + b[:, None] * np.sin(a),
                ],
                axis=2,
            )
            g.grid(coords, "Skin", wrist, s < 0)

        if cfg["openShoulders"]:
            ellipse(
                [
                    [48, 969, -35, 18, 17],
                    [72, 972, -36, 29, 28],
                    [97, 976, -37, 32, 32],
                    [116, 977, -38, 29.4, 31],
                    [152, 977, -38, 26, 27],
                    [173, 977, -38, 24, 25],
                    [205, 977, -38, 20, 21],
                ]
            )
        ellipse(
            [
                [400, 977, -38, 12.8, 15.8],
                [424, 977, -38, 13.2, 16.5],
                [445, 977, -38, 12.1, 17.4],
                [457, 977, -38, 11, 17.2],
                [476, 976.8, -38, 12.2, 22],
                [492, 976, -37.6, 11.5, 25.9],
                [503, 976, -37.4, 9.6, 26],
                [509, 976, -37, 7.8, 24.5],
                [513, 976, -37, 3, 21],
                [514, 976, -37, 1.2, 16],
            ]
        )
        for f in [*digits, "Thumb"]:
            pts = digit_path(f, s)
            r = digits[f][-1] if f != "Thumb" else 7.65
            roots = vec([0, 1, 2, 3])
            dist = PchipInterpolator(roots, pts)
            names = ["Hand" + k] + [
                f + w + k for w in ("Proximal", "Intermediate", "Distal")
            ]

            def skin(p, s=s, pts=pts, names=names):
                u = np.interp(p[0] * s, pts[:, 0] * s, roots)
                if u < 0.47:
                    return joint(names[0], names[1], ramp(-0.06, 0.46, u))
                if u < 1.5:
                    return joint(names[1], names[2], ramp(0.64, 1.36, u))
                return joint(names[2], names[3], ramp(1.62, 2.38, u))

            controls = [
                (-0.28, 1.06),
                (0, 1.08),
                (0.3, 1.0),
                (0.78, 0.89),
                (0.99, 0.94),
                (1.41, 0.81),
                (1.94, 0.79),
                (2.34, 0.737),
                (2.7, 0.726),
                (2.86, 0.59),
                (2.96, 0.36),
                (3, 0.032),
            ]
            ring = np.linspace(-0.28, 3, 38)
            centers = dist(ring)
            radius = r * PchipInterpolator(*zip(*controls))(ring)[:, None, None]
            if f == "Thumb":
                radius *= 1 + 0.37 * ramp(0.88, 0, ring)[:, None, None]
            u = unit(np.gradient(centers, axis=0))
            v = unit(np.cross(u, (0, 1, 0)))
            h = unit(np.cross(v, u))
            a = ang(14)[None, :, None]
            g.grid(
                centers[:, None, :]
                + radius
                * (v[:, None, :] * np.sin(a) + h[:, None, :] * np.cos(a) * 1.03),
                "Skin",
                skin,
            )
            rows = np.linspace(2.23, 2.87, 10)
            fw = unit(pts[3] - pts[2])
            normal = unit(np.cross(fw, (0, 1, 0)))
            w = unit(np.cross(normal, fw))
            w2 = vec([-0.65, -0.44, -0.2, 0, 0.2, 0.44, 0.65])[None, :]
            v2 = w2 * (1.0 - 0.35 * (np.linspace(-1, 1, len(rows))[:, None] ** 4))
            nail = (
                dist(rows)[:, None, :]
                + (v2[..., None] * normal + np.sqrt(1 - v2**2)[..., None] * w)
                * (PchipInterpolator(*zip(*controls))(rows) * 1.05 + 0.015)[
                    :, None, None
                ]
                * r
            )
            g.grid(nail, "Nail", skin)
    ob = g.finish()
    ob.name = ob.data.name = "Body_base"
    return ob


body = anatomy()
