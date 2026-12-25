"""Read native Blender geometry, not a screenshot. Export packed maps verbatim with a selectable UV overlay."""

from pathlib import Path
import json
import bpy
import hashlib
import numpy as np


def undo(v, cfg):
    x, y, z = v.T * 10.0
    y = y - cfg["platform"] - cfg["stretch"]
    for _ in range(8):
        if _ == 0:
            a, b = x, y
        f = np.clip((b - 998) / 43, 0, 1) * np.clip((180 - np.abs(a)) / 40, 0, 1)
        k = 1.0 - (1 - cfg["crownScale"]) * f * f * (3 - 2 * f)
        a = x / k
        b = 1000 + (y - 1000) / k
    return np.stack([a, b, (z + 38) / k - 38], 1)


def examine(source, meta, out, all_maps=False):
    info = json.loads(meta.read_text("utf8"))
    bpy.ops.wm.open_mainfile(
        filepath=str(source.resolve()), load_ui=False, use_scripts=False
    )
    o = bpy.data.objects["Body"]
    m = o.data
    assert len(m.vertices) == info["vertices"]
    assert [k.name for k in m.shape_keys.key_blocks] == info["keys"]
    assert len(bpy.data.libraries) == 0
    out.mkdir(exist_ok=True, parents=True)
    for item, desc in info["images"].items():
        img = bpy.data.images[item]
        assert (
            img.packed_file
            and hashlib.sha256(img.packed_file.data).hexdigest() == desc["sha256"]
        ), item
        if all_maps or item in ("Portrait.png", "Studio_Face_Effect.png"):
            assert Path(item).name == item
            (out / item).write_bytes(img.packed_file.data)
    ids = np.empty(len(m.vertices), np.int32)
    m.attributes["portrait_piece"].data.foreach_get("value", ids)
    uv = np.empty(2 * len(m.loops), np.float32)
    m.uv_layers.active.data.foreach_get("uv", uv)
    assert hashlib.sha256(uv.tobytes()).hexdigest() == info["uvSha256"]
    uv = uv.reshape(-1, 2)
    uv[:, 1] = 1.0 - uv[:, 1]
    points = np.rint(uv * 4096).astype(int)

    def coordinates(key):
        coords = np.empty(len(m.vertices) * 3, np.float32)
        key.data.foreach_get("co", coords)
        return undo(coords.reshape(-1, 3).astype(float), info["sourceScale"])

    basis = coordinates(m.shape_keys.key_blocks[0])
    deltas = {}
    for key in m.shape_keys.key_blocks:
        disp = np.rint((coordinates(key) - basis) * 1000.0).astype("i")
        indices = np.nonzero(np.any(disp != 0, axis=1))[0]
        deltas[key.name] = np.column_stack((indices, disp[indices])).ravel().tolist()
    space = {
        "points": np.rint(basis * 1000.0).astype("i").ravel().tolist(),
        "deltas": deltas,
    }
    areas = {}
    for tag, row in info["regions"].items():
        group = o.vertex_groups["Study." + tag]
        count = sum(any(g.group == group.index for g in v.groups) for v in m.vertices)
        assert count == row["count"]
        segments = set()
        for face in m.polygons:
            if ids[face.vertices[0]] not in row["islands"]:
                continue
            indices = list(face.loop_indices)
            for i, j in zip(indices, indices[1:] + indices[:1]):
                a, b = sorted([tuple(points[i]), tuple(points[j])])
                segments.add(f"M{a[0]} {a[1]}L{b[0]} {b[1]}")
        edges = [
            int(i)
            for e in m.edges
            if ids[e.vertices[0]] in row["islands"]
            for i in e.vertices
        ]
        areas[tag] = dict(
            edges=edges,
            count=count,
            box=row["uvBounds"],
            path="".join(sorted(segments)),
        )
    report = {
        "space": space,
        "case": info["character"],
        "areas": areas,
        "motion": info["expressionMovementMm"],
    }
    html = Path(__file__).with_name("atlas.html").read_text("utf-8")
    (out / "uv.html").write_text(
        html.replace("/*HEAD*/{}", json.dumps(report, ensure_ascii=False)), "utf8"
    )
    print(
        "OK", info["character"], len(info["images"]), len(areas), len(info["keys"]), out
    )


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("project", type=Path)
    ap.add_argument("--maps", action="store_true")
    args = ap.parse_args()
    wd = args.project.resolve() / "工程"
    examine(
        wd / "native.blend", wd / "native.json", wd / "qa" / "head-study", args.maps
    )
