"""Long hair with a woven half-up crown. The volume breaks into unequal curls at the ends."""

material("Copper", tex="art/Copper.png")
exec(compile(Path("crownfit.py").read_text("utf8"), "crownfit.py", "exec"), globals())


class CopperLocks(Geo):
    def grid(self, pt, mat, bone="Head", reverse=False, uv=None, driver=None):
        rows, n = pt.shape[:2]
        x = (
            vec(
                [
                    -1,
                    -0.96,
                    -0.77,
                    -0.42,
                    -0.1,
                    0.29,
                    0.73,
                    0.95,
                    1,
                    0.8,
                    0.39,
                    -0.19,
                    -0.77,
                    -1,
                ]
            )
            if n == 14
            else np.sin(ang(n - 1))
        )
        if n == 14:
            strip = self.chart or 0
        else:
            strip = 6 + len(self.p) % 2
        v = np.linspace(0.006, 0.994, rows)[:, None]
        v = np.clip(
            v
            + 0.007 * sin(self.count * 1.37)
            + np.linspace(0, 1, rows)[:, None] * 0.014 * np.sin(x * 5 + self.count),
            0.005,
            0.995,
        )
        u = (strip + 0.50 + x * 0.483) / 8
        # grid stores already flipped V's, like the source atlas
        uv2 = np.stack([v * 0 + u[None, :], v], -1)
        mat = "Copper"
        if n == 14:
            mat = "Fringe"
            # Hand-painted luster for broad ribbons. Braided cords keep separate cross-weave UVs.
            lane = (
                0
                if strip == 0
                else (
                    5 + self.count % 3 if strip == 5 else 12 + (self.count + strip) % 4
                )
            )
            xx = np.clip(x * 0.5 + 0.5, 0, 1)
            field = 0.004 + 0.992 * np.linspace(0, 1, rows)
            if pt[0, :, 1].mean() > 1200.0 and pt[-1, :, 1].mean() < 1145:
                j = np.argmin(abs(pt.mean(axis=1)[:, 1] - 1178))
                from scipy.interpolate import PchipInterpolator

                field = PchipInterpolator(
                    [0.0, np.clip(j / (rows - 1), 0.08, 0.91), 1.0],
                    [0.006, 0.402, 0.992],
                )(np.linspace(0, 1, rows))
            if pt[0, :, 1].mean() < 1100:
                field = 0.125 + 0.871 * field
            uv2 = np.stack(
                np.broadcast_arrays(
                    (lane + 0.016 + xx * 0.968)[None, :] / 16, field[:, None]
                ),
                axis=-1,
            )
        super().grid(pt, mat, bone, reverse, uv2, driver)
        self.count += 1


def plait(h, rows, guide, bone, radius, pitch, turn=0, support=None, group="band"):
    path, t = arc(rows, max(42, int(pitch * 17)))
    if support is not None:
        path, t, guide = support(path, group=group)
    u = unit(np.cross(guide, t))
    v = np.cross(t, u)
    c = np.linspace(0, 1, len(path))
    a = c * pitch * 2 * pi
    for j in range(3):
        phi = a + turn + 2 * pi * j / 3
        radius1 = radius * (0.74 + 0.21 * np.sin(pi * c) - 0.31 * c**3)
        center = path[:, :3] + radius1[:, None] * (
            u * np.cos(phi[:, None]) * 0.527 + v * np.sin(2 * phi[:, None]) * 0.22
        )
        d = unit(np.gradient(center, axis=0))
        b = unit(np.cross(guide, d))
        n = np.cross(d, b)
        th = L(-pi, pi, 11)[None, :, None]
        m = radius1[:, None, None]
        pp = center[:, None, :] + m * (
            np.sin(th) * b[:, None, :] * 0.474 + np.cos(th) * n[:, None, :] * 0.378
        )
        tint = 1.0 - np.cos(th[0, :, 0])
        tx = 255 + np.sin(th[0, :, 0]) * 11
        ty = 83 + 8 * np.sin(phi * 2)[:, None] + tint[None, :] * 4
        uv = np.stack((tx[None, :] + ty * 0, ty), axis=-1) / 520
        h.grid(pp, "Fringe", bone, uv=uv)


def floatFront(p):
    x, y, z = p
    key = (
        "ArtFront" + ("L" if x > 0 else "R"),
        [722, 868, 975, 1040, 1112],
        [4, 3, 2, 1, 0],
    )
    amount = float(ramp(1032, 929, y)) * 0.89
    return [(b, w * (1.0 - amount)) for b, w in weights(key, y)] + [("Chest", amount)]


def lock_finish(h):
    h.weights = {}
    for j, vtx in enumerate(h.p):
        for name, wgt in floatFront(vtx):
            if wgt > 0.0001:
                h.weights.setdefault((name, round(float(wgt), 6)), []).append(j)
    h.finish()


def fallCurves():
    # Break only below the shoulders. The guide of each curl continues one group
    # from the main hair surface and its UVs, to preserve the painted flow.
    guides = [
        # inner half of the V silhouette
        [
            (15, 871, -216, 21, 7),
            (23, 816, -233, 24, 8),
            (51, 754, -255, 25, 9),
            (53, 698, -270, 20, 8),
            (22, 636, -279, 17, 7),
            (-19, 592, -272, 13, 5),
            (-24, 561, -265, 7, 3),
            (-2, 549, -263, 0.18, 0.09),
        ],
        [
            (58, 868, -211, 21, 8),
            (84, 799, -234, 21, 8),
            (92, 751, -234, 19, 8),
            (67, 673, -246, 17, 7),
            (61, 622, -252, 16, 6),
            (92, 568, -260, 12, 5),
            (110, 533, -261, 9, 3),
            (92, 506, -262, 5, 2),
            (71, 511, -268, 0.14, 0.07),
        ],
        [
            (101, 859, -199, 25, 8),
            (108, 819, -206, 24, 8),
            (140, 751, -212, 20, 8),
            (137, 702, -226, 21, 9),
            (108, 653, -226, 18, 8),
            (98, 608, -217, 14, 6),
            (118, 571, -213, 9, 3),
            (154, 567, -203, 0.17, 0.12),
        ],
        [
            (133, 875, -178, 24, 8),
            (174, 809, -186, 25, 10),
            (168, 743, -190, 24, 9),
            (161, 702, -193, 22, 9),
            (192, 646, -199, 17, 7),
            (184, 598, -200, 13, 6),
            (140, 568, -189, 8, 4),
            (118, 575, -181, 0.14, 0.06),
        ],
        [
            (148, 881, -155, 24, 9),
            (183, 823, -157, 22, 9),
            (212, 762, -150, 22, 8),
            (218, 706, -150, 18, 8),
            (203, 653, -149, 17, 8),
            (174, 621, -146, 10, 4),
            (143, 627, -150, 0.12, 0.08),
        ],
        [
            (144, 891, -105, 20, 7),
            (184, 855, -125, 22, 7),
            (209, 810, -118, 23, 8),
            (239, 764, -104, 18, 7),
            (241, 709, -96, 15, 6),
            (224, 688, -91, 11, 5),
            (209, 689, -87, 6, 3),
            (199, 704, -94, 0.17, 0.08),
        ],
    ]
    for side_ in [-1, 1]:
        for j in range(5, -1, -1) if side_ < 0 else range(6):
            m = vec(guides[j])
            k = ramp(870, 612, m[:, 1])
            if side_ < 0:
                m[:, 0] += (
                    k * vec([13, 2, -5, 3, 14, 10])[j]
                    + k * np.sin(m[:, 1] * 0.027 + 1.6 * j) * 10
                )
                m[:, 1] += k * vec([-23, 57, -31, 51, -40, 11])[j]
                m[:, 2] += k * vec([47, 47, 37, 18, 6, 5])[j]
                if j == 1:
                    m[:, 0] -= 12 * k
                if j == 3:
                    m[1:5, 0] = [171, 171, 174, 197]
                    m[1:5, 1] = [810, 760, 711, 667]
                    m[1:5, 3] = [24, 21, 19, 16]
            m[:, 0] *= side_
            norm = (
                side_ * [0.09, 0.23, 0.26, 0.57, 0.79, 1][j],
                0,
                [-1, -1, -1, -0.92, -0.71, -0.18][j],
            )
            yield m, norm, side_ * [0.3, -0.39, 0.73, 0.44, -0.41, 0.48][j]


def hairdo():
    material("Crown", tex="art/Crown.png", double=True)

    def rear(k):
        return ("ArtBack" + k, [537, 716, 908, 1090, 1186], [4, 3, 2, 1, 0])

    cap = continuous_fall(
        [
            [0, 1232, 8, 3, 16, -11, 1.64, -1],
            [0.052, 1244, 36, 37, 10, -29, 1.68, -1],
            [0.103, 1230, 66, 83, 6, -38, 1.93, -1],
            [0.178, 1196, 89, 114, 2, -42, 1.975, -2],
            [0.231, 1169, 100, 125, 0, -43, 1.95, -2],
            [0.303, 1131, 104, 129, 0, -45, 1.925, -3],
            [0.381, 1091, 106, 130, 0, -48, 1.766, -3],
            [0.48, 1036, 111, 133, 0, -57, 1.48, -1],
            [0.57, 986, 118, 129, -1, -77, 1.236, -1],
            [0.705, 916, 139, 114, -1, -105, 1.34, -1],
            [0.8, 865, 151, 111, 0, -104, 1.69, -2],
            [0.89, 809, 176, 114, 0, -111, 1.64, -3],
            [1.0, 752, 182, 113, 0, -118, 1.56, -5],
        ],
        rig=rear,
        sections=12,
        cascades=list(fallCurves()),
        comb=dict(
            release=762,
            rings=[
                (
                    877,
                    [
                        (-151, -108),
                        (-145, -149),
                        (-127, -177),
                        (-101, -195),
                        (-71, -208),
                        (-37, -216),
                        (-3, -218),
                        (33, -216),
                        (70, -207),
                        (100, -196),
                        (126, -177),
                        (148, -148),
                        (153, -105),
                    ],
                    5.9,
                    0.78,
                ),
                (
                    820,
                    [
                        (-209, -97),
                        (-193, -136),
                        (-164, -170),
                        (-125, -189),
                        (-85, -208),
                        (-47, -223),
                        (-3, -224),
                        (49, -225),
                        (90, -211),
                        (133, -196),
                        (168, -175),
                        (195, -140),
                        (213, -93),
                    ],
                    7.0,
                    1.65,
                ),
            ],
        ),
    )
    drape = groom_envelope(cap, extra=("__none__",))
    band = CopperLocks("Art_Band")
    band.count = 0
    fringe = CopperLocks("Art_Lock")
    fringe.count = 0
    weave = CopperLocks("Art_Weave")
    weave.count = 0
    h = CopperLocks("Art_Tresses")
    h.count = 0
    for s in [1, -1]:
        k = side(s)
        back = ("ArtBack" + k, [537, 716, 908, 1090, 1186], [4, 3, 2, 1, 0])
        front = ("ArtFront" + k, [722, 868, 975, 1040, 1112], [4, 3, 2, 1, 0])

        def strand(ctrl, d=(0.3, 0, -1), chart="fall", tw=0, b=back, count=46):
            pts = vec(ctrl)
            pts[:, 0] *= s
            normal = vec(d)
            normal[0] *= s
            h.chart = (
                0
                if chart == "under"
                else (5 if chart == "plain" else (1 + h.count % 4))
            )
            if b == back:
                # Keep the curl roots behind the mantle. Preserve the full silhouette below.
                dcy = ramp(755.0, 927.0, pts[:, 1])
                pts[:, 0] *= 1.0 - dcy * 0.36
                pts[:, 2] = (pts[:, 2] + 84) * (1.0 - dcy * 0.415) - 84
                pts[:, 1] = np.minimum(pts[:, 1], 1150.0 + (pts[:, 1] - 1150.0) * 0.37)
            sheet(h, pts, normal, b, twist=tw * s, steps=count, chart=chart)

        # compact, lower-value lining between the outer locks
        for i in range(5):
            a = (i + 0.37) * 0.29
            x = sin(a)
            z = -cos(a)
            depth = 65
            end = 596 + 41 * x + 15 * cos(i * 3.7 + s * 0.91)
            strand(
                [
                    (58 * x, 1159, -51 + 67 * z, 24, 11),
                    (79 * x, 1083, -50 + 85 * z, 25, 13),
                    (77 * x, 967, -95 + 48 * z, 28, 11),
                    (125 * x, 849, -116 + 29 * z, 35, 16),
                    (157 * x, 757, -113 + 56 * z, 38, 16),
                    (173 * x, 675, -104 + 70 * z, 32, 13),
                    (153 * x + 18, end + 22, -129 + 40 * z, 16, 9),
                    (151 * x + 4, end, -128 + 38 * z, 0.17, 0.13),
                ],
                (x, 0, z - 0.5),
                "under",
                0.10,
            )
        # A smaller family of curls underneath, kept forward of the continuous outer surface.
        for i in range(3):
            a = (i + 0.49) / 3
            f = sin(s * 0.8 + i * 1.13)
            x = a * 141
            dt = 21 * cos(i * 2.9 + 1.3 * s)
            strand(
                [
                    (x * 0.48, 974, -115, 9, 5),
                    (x * 0.73, 875, -154, 21, 8),
                    (x + 14, 813, -161, 25, 10),
                    (x + 31 * f, 755, -170, 31, 12),
                    (x - 22 * f, 669 + dt, -182 + 33 * a, 24, 11),
                    (x - 12, 610 + dt, -162, 20, 7),
                    (x + 22, 576 + dt, -152, 14, 6),
                    (x + 42, 548 + dt, -144, 9, 4),
                    (x + 25, 527 + dt, -142, 5, 2),
                    (x, 535 + dt, -137, 0.11, 0.07),
                ],
                (0.41, 0, -1),
                "leaf",
                0.3 * f,
                count=77,
            )
        # Wider springing waves, separated voids in the silhouette.
        for i in (0, 1, 2):
            end = [555, 612, 604, 548][i] + 13 * s
            shift = [-0.13, 0.63, 0.06, -0.2][i]
            ext = [298, 254, 282, 210][i] + s * 6
            sign = sin(4 * i + 0.7 * s)
            p0 = -66 - i * 14
            rows = [
                (70, 1116, p0, 1, 1),
                (85, 1069, p0 - 6, 15, 9),
                (101, 1028, p0 - 9, 18, 10),
                (119, 968, p0 - 36, 19, 11),
                (155 + 7 * sign, 884, p0 - 47, 19, 10),
                (214 + 19 * sign, 817 + i * 6, p0 - 69, 19, 10),
                (ext - 12, 758 + sign * 39, p0 - 45, 16, 9),
                (ext, 694 + 21 * sign, p0 - 20, 14, 8),
                (ext - 26, end + 59, p0 + 6, 13, 6),
                (ext - 79, end + 13, p0 - 8, 10, 5),
                (ext - 104, end + 22, p0 - 32, 6, 3),
                (ext - 113, end + 34, p0 - 53, 0.1, 0.05),
            ]
            if i == 0:
                rows[-5:] = [
                    (ext + 12, 692, p0 + 12, 5.8, 3.6),
                    (ext - 22, 650, p0 + 31, 5.7, 3.2),
                    (ext - 70, 661, p0 + 32, 5, 3.2),
                    (ext - 67, 698, p0 + 31, 2.3, 1),
                    (ext - 49, 701, p0 + 27, 0.11, 0.07),
                ]
            if i == 1:
                rows[-6:] = [
                    (228, 778, -133, 25, 12),
                    (219, 703, -101, 24, 10),
                    (239, 631, -77, 19, 8),
                    (210, 566, -60, 12, 6),
                    (163, 554, -48, 7, 3),
                    (142, 586, -41, 0.12, 0.08),
                ]
            if i == 2:
                rows[-6:] = [
                    (239, 787, -191, 22, 9),
                    (233, 716, -181, 24, 12),
                    (273, 632, -145, 19, 9),
                    (256, 568, -126, 13, 7),
                    (216, 557, -102, 5, 2.5),
                    (203, 579, -95, 0.1, 0.08),
                ]
            strand(
                rows,
                (0.56, shift, 1),
                ["leaf", "fall", "cut", "leaf"][i],
                0.51 * sign,
                count=86,
            )
            tr = vec(rows)
            tr[:, 0] += L(0.05, 1, len(tr)) * 18
            tr[:, 2] += 8
            tr[:, 3] *= 0.15
            tr[:, 4] *= 0.17
            strand(tr, (0.55, shift, 1), "plain", 0.38 * sign, count=69)
        # A fine outside arc, independent from the flat shapes
        strand(
            [
                (92, 1100, -82, 0.1),
                (121, 993, -132, 3.2),
                (194, 877, -181, 3.1),
                (266, 820, -146, 3.1),
                (304, 743, -112, 3.9),
                (284, 704, -104, 3.1),
                (226, 663, -112, 1.6),
                (202, 632, -97, 0.1),
            ],
            (0.76, 0, 1),
            "plain",
            0.54,
            count=71,
        )
        # The front curtain follows a separate channel beside the woven lock.
        fall = h
        h = fringe
        strand(
            [
                (78, 1121, -47, 0.06, 0.06),
                (77, 1078, -34, 7, 4),
                (74, 1036, -24, 7, 4),
                (70, 1009, 11, 7, 4),
                (71, 982, 59, 8, 5),
                (69, 951, 76, 8, 5),
                (68, 898, 75, 8, 4),
                (62, 839, 72, 8, 4),
                (75, 790, 74, 9, 5),
                (109, 734, 85, 10, 4),
                (127, 700, 113, 8, 4),
                (121, 676, 137, 6, 3),
                (104, 662, 155, 4, 2),
                (90, 666, 155, 0.1, 0.05),
            ],
            (0.3, 0, 1),
            "fall",
            0.37,
            front,
            79,
        )
        strand(
            [
                (77, 1116, -48, 0.12),
                (78, 1080, -33, 3),
                (76, 1032, -24, 3.6),
                (71, 1005, 19, 3.4),
                (78, 957, 66, 4.2),
                (74, 908, 72, 4),
                (70, 843, 70, 4),
                (85, 782, 78, 4),
                (103, 749, 87, 2),
                (122, 722, 83, 0.12),
            ],
            (0.6, 0, 1),
            "leaf",
            0.24,
            front,
        )
        strand(
            [
                (78, 1103, -49, 0.075),
                (82, 1070, -34, 1.17),
                (76, 1028, -13, 1.2),
                (73, 1001, 30, 1.42),
                (75, 931, 79, 1.3),
                (69, 859, 75, 1.35),
                (66, 821, 77, 0.1),
            ],
            (0.44, 0, 1),
            "plain",
            -0.11,
            front,
        )
        h = weave
        plait(
            h,
            [
                (83 * s, 1110, -52),
                (78 * s, 1070, -48),
                (58 * s, 1030, -23),
                (54 * s, 1006, 4),
                (50 * s, 979, 57),
                (52 * s, 945, 90),
                (51 * s, 913, 104),
                (53 * s, 894, 107),
            ],
            (0.38 * s, 0, 1),
            front,
            7.4,
            5.65,
            s * 0.38,
        )
        strand(
            [
                (53, 897, 107, 5.3),
                (56, 881, 107, 6.8),
                (57, 864, 102, 4),
                (48, 848, 98, 0.15),
            ],
            (0.2, 0, 1),
            "leaf",
            -0.28,
            front,
        )
        h = fall
    # Rear band is evaluated only on the continuous cap, without ornaments.
    for s in [1, -1]:
        plait(
            band,
            [
                (82 * s, 1140, -10),
                (99 * s, 1130, -49),
                (87 * s, 1117, -100),
                (54 * s, 1104, -148),
                (1 * s, 1093, -175),
            ],
            (0.47 * s, 0, -1),
            "Head",
            14.0,
            4.03,
            s * 0.1,
            drape,
            "braid-" + side(s),
        )
    band.finish()
    lock_finish(weave)
    # Nape and side curls occupy the space between the gown and the shell.
    pts = vec(h.p)
    x, y, z = pts.T
    guard = ramp(848.0, 972.0, y) * ramp(1135.0, 1050.0, y)
    z[:] -= (z + 137) * guard * 0.73
    protect = ramp(104.0, 176.0, np.abs(x))
    z[:] += np.maximum(0.0, -z - 30) * protect * 0.695
    z[:] -= (
        38.0
        * ramp(106.0, 142.0, x)
        * ramp(219.0, 182.0, x)
        * ramp(740.0, 805.0, y)
        * ramp(942.0, 895.0, y)
    )
    z[:] += (
        14
        * ramp(139.0, 167.0, x)
        * ramp(221.0, 194.0, x)
        * ramp(788.0, 845.0, y)
        * ramp(923.0, 879.0, y)
    )
    h.p = list(pts)
    # Lift the front curls off the raised edge of the blouse, without lifting their roots.
    loose = vec(fringe.p)
    v = loose[:, 1]
    loose[:, 2] += 7.2 * ramp(842.0, 886.0, v) * ramp(952.0, 916.0, v)
    fringe.p = list(loose)
    lock_finish(fringe)
    h.finish()
    g = Garment("Tie", floatFront)
    for s in (1, -1):
        g.trim((53 * s, 894, 107), (0, 1, 0), 6, 0, 1.6, "!ArtGilt", floatFront)
    g.finish()
    g = Garment("Aster", "Head")
    bow(g, (112, 1145, -23), (0.81, -0.07, 0.57), 36, -0.63, 1, 0.888)
    flower(g, (94, 1158, 30), (0.55, 0.09, 0.91), 32, True, 0.12)
    cord(g, [(94, 1157, 26), (103, 1151, 14), (112, 1145, -18)], 5, "cacao")
    for x, y, z in [(113, 1125, 13), (126, 1111, -3), (126, 1095, -24)]:
        cord(
            g,
            [(99, 1152, 26), (112, 1147, 6), (x - 3, y + 11, z - 3), (x, y, z)],
            1.38,
            "!ArtBrass",
        )
        tassel(g, (x, y, z), 46 + (x - 100) * 0.32, 25, "ivory", 0.104)
    flower(g, (0, 1094, -194), (0, 0, -1), 21, True, 0.16)
    g.pin((0, 1094, -188), (0, 0, -1), 9.0, 13.0, "cacao", N=24)
    for s in (1, -1):
        end = (8 * s, 1079, -213)
        cord(
            g,
            [(0, 1095, -192), (4 * s, 1090, -201), (7 * s, 1084, -210), end],
            1.6,
            "!ArtBrass",
        )
        tassel(g, end, 52, 25 + 8 * s, "ivory", 0.072 * s, depth=-0.224)
    g.finish()


hairdo()
