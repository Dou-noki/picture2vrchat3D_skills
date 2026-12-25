"""Derive an editable head, eye regions and facial shape keys from a supplied release.
Run via studio.py in a NEW output project's working directory.
"""

from pathlib import Path as P
import sys
import json
import hashlib
import tempfile
import shutil
import bpy
import numpy as np
from scipy.sparse import coo_matrix, csgraph
from mathutils import Quaternion
from compare import glb
from head_study import examine, undo
from reference import validate, CATALOG
from kit import ASSETS, read, sha


def sections(face):
    vs = face.data.vertices
    edges = np.array([e.vertices[:] for e in face.data.edges])
    _, labels = csgraph.connected_components(
        coo_matrix((np.ones(len(edges)), edges.T), shape=(len(vs), len(vs))),
        directed=False,
    )
    return labels


def remap(original, face, tmp):
    m = face.data
    a = m.attributes.new("_point", "FLOAT", "POINT")
    a.data.foreach_set("value", np.arange(len(m.vertices), dtype="f"))
    bpy.ops.object.select_all(action="DESELECT")
    face.select_set(True)
    bpy.context.view_layer.objects.active = face
    bpy.ops.export_scene.gltf(
        filepath=str(tmp),
        use_selection=True,
        export_attributes=True,
        export_format="GLB",
        export_animations=False,
        export_skins=False,
        export_morph=False,
    )
    m.attributes.remove(m.attributes["_point"])
    old, read, labels, *_ = glb(original)
    now, load, *_ = glb(tmp)
    assert len(now) == len(old) == 2
    groups = []
    for p, b in zip(old, now):
        sr = read(p["attributes"]["TEXCOORD_0"])
        dst = load(b["attributes"]["TEXCOORD_0"])
        s0 = read(p["indices"]).ravel()
        d0 = load(b["indices"]).ravel()

        if len(s0) != len(d0):
            raise ValueError("Reference face corner count changed")
        ids = load(b["attributes"]["_POINT"]).ravel().astype(int)
        groups.append((p, sr, s0, ids, dst, d0))
    return groups, read, labels


def mapped(original, face):
    with tempfile.TemporaryDirectory(prefix="p2v-uv-") as temp:
        groups, read, names = remap(original, face, P(temp) / "map.glb")
    pos = np.full((len(names) + 1, len(face.data.vertices), 3), np.nan, dtype="f")
    for p, sr, s0, ids, dst, d0 in groups:
        vertex_ids = ids[d0].copy()
        for i in np.flatnonzero(np.max(abs(sr[s0] - dst[d0]), 1) > 1e-7):
            cand = np.flatnonzero(np.max(abs(dst[d0] - sr[s0[i]]), 1) < 1e-7)
            assert len(cand) > 0
            vertex_ids[i] = ids[d0[cand[np.argmin(abs(i - cand))]]]
        v = read(p["attributes"]["POSITION"])
        bykey = np.stack([v] + [v + read(t["POSITION"]) for t in p["targets"]])
        pos[:, vertex_ids] = bykey[:, s0]
        diff = np.abs(pos[:, vertex_ids] - bykey[:, s0]).max(axis=(0, 2))

        assert max(diff) < 1.0e-6, "Ambiguous split vertex on expression transfer"

    assert np.isfinite(pos).all()
    return ["Basis"] + names, pos * 100


def save(f, x):
    f.write_text(json.dumps(x, ensure_ascii=False, indent=2) + "\n", "utf8")


parts = {
    "Claude": "Band Weave Lock Tresses Tie Aster",
    "Gemini": "VeilR StreakR VeilL StreakL Corona CometTie PinnaL PinnaR OrbitR OrbitL SignR SignL",
    "GPT": "Band Lock Tresses Crown",
}
# Isolate the finished head, with its hair layers and attached ornaments.


def make(n, root, scratch):
    validate(root, n)
    initial = root / "01_模型" / (n + "_全身")
    cfg = read(ASSETS / "designs" / n / "design.json")["body"]
    # Save under a clean path so relative packed-file refresh cannot read neighbouring files.
    local = scratch / "source.blend"
    shutil.copyfile(initial.with_suffix(".blend"), local)
    (scratch / "textures").mkdir()
    bpy.ops.wm.open_mainfile(filepath=str(local), load_ui=False, use_scripts=False)
    if bpy.data.libraries:
        raise ValueError("Unpacked external data in Blender project")
    bpy.context.preferences.filepaths.save_version = 0
    face = bpy.data.objects["Body"]
    # The exported expression set has corrections beyond the editable file.
    keys, pts = mapped(initial.with_suffix(".glb"), face)
    skin_prefix = face.data.materials[0].name.removesuffix("_Face")

    def tidy(name):
        return name.replace("Rin_", "Art_").replace(skin_prefix + "_", "Studio_")

    arm = bpy.data.objects["Armature"]
    keep = {"Armature", "Hair_Base", "Hair", "Body"} | {
        "Rin_" + v for v in parts[n].split()
    }
    for obj in list(bpy.data.objects):
        if obj.name not in keep and not obj.name.startswith("Studio_"):
            bpy.data.objects.remove(obj, do_unlink=True)
    for obj in bpy.context.scene.objects:
        obj.name = tidy(obj.name)
        obj.data.name = obj.name
        for k in list(obj.keys()):
            del obj[k]
        for k in list(obj.data.keys()):
            del obj.data[k]
        if obj.type == "MESH":
            for group in obj.vertex_groups:
                group.name = tidy(group.name)
            used = set(
                w.group for v in obj.data.vertices for w in v.groups if w.weight > 0.0
            )
            for group in list(obj.vertex_groups)[::-1]:
                if group.index not in used:
                    obj.vertex_groups.remove(group)
    for b in arm.data.bones:
        b.name = tidy(b.name)
    for o in bpy.data.objects:
        o.select_set(False)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm.data.edit_bones
    needed = {
        g.name
        for o in bpy.context.scene.objects
        if o.type == "MESH"
        for g in o.vertex_groups
    } | {"Head", "Neck"}
    for name in list(needed):
        b = bones.get(name)
        while b and b.name != "Head":
            needed.add(b.name)
            b = b.parent
    for b in list(bones):
        if b.name not in needed:
            bones.remove(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.select_set(False)
    arm.name = "HeadRig"
    arm.location.z = 0
    face.shape_key_clear()
    face.data.vertices.foreach_set("co", pts[0].ravel())
    for key, a in zip(keys, pts):
        k = face.shape_key_add(name=key, from_mix=False)
        k.data.foreach_set("co", a.ravel())
        k.value = 0
    face.active_shape_key_index = 0
    face.data.update()
    mesh = face.data
    idx = sections(face)
    lab = mesh.attributes.new("portrait_piece", "INT", "POINT")
    lab.data.foreach_set("value", idx.astype("i"))
    data = undo(pts[0], cfg)

    def pick(name, p):
        v = np.flatnonzero(np.isin(idx, p))
        if len(v):
            face.vertex_groups.new(name="Study." + name).add(v.tolist(), 1.0, "REPLACE")

    areas = dict(
        Contour=[59],
        Ear=[0, 1],
        Nose=[2],
        Brow=[15, 31],
        Liner=[68, 69],
        Crease=[18, 34],
        Rim=[20, 21, 23, 24, 36, 37, 39, 40],
        Lashes=[26, 27, 28, 29, 30, 42, 43, 44, 45, 46],
        Iris=[47, 49],
        Pupil=[48, 50],
        Glint=[51, 52, 53, 54, 55, 56, 57, 58, 64, 65, 66, 67],
        Mouth=[70, 71, 72],
        FX=[80, 81, 82],
    )
    for tag, ids in areas.items():
        pick(tag, ids)

    def measure(ids, arr=data):
        v = arr[np.isin(idx, ids)]
        return {
            "count": len(v),
            "low": np.round(v.min(0).astype(float), 4).tolist(),
            "high": np.round(v.max(0).astype(float), 4).tolist(),
        }

    arr = face.data.uv_layers.active.data
    uv = np.empty(len(arr) * 2, np.float32)
    arr.foreach_get("uv", uv)
    points = np.array([p.vertex_index for p in mesh.loops])
    marks = {}
    for tag, ids in areas.items():
        v = uv.reshape(-1, 2)[np.isin(idx[points], ids)]
        m = measure(ids)
        marks[tag] = dict(
            islands=ids,
            **m,
            uvBounds=[
                v.min(0).astype(float).round(5).tolist(),
                v.max(0).astype(float).round(5).tolist(),
            ],
        )
    eyes = {
        t: measure([i])
        for t, i in dict(
            iris=47, pupil=48, lash=68, brow=15, catchLight=65, waterline=26
        ).items()
    }
    pivots = {}
    for b in ("LeftEye", "RightEye", "Head", "Neck"):
        bone = arm.data.bones[b]
        pivots[b] = (
            undo(np.array([bone.head_local[:], bone.tail_local[:]]), cfg)
            .round(6)
            .tolist()
        )
    records = dict(
        character=n,
        units="mm in author coordinates before proportion adjustment",
        axes="X = character left, Y = up, Z = forward",
        sourceScale=cfg,
        anchors=pivots,
        regions=marks,
        eyeLeft=eyes,
        keys=keys,
        vertices=len(data),
        uvLoops=len(uv) // 2,
        uvSha256=hashlib.sha256(uv.tobytes()).hexdigest(),
        expressionMovementMm={},
    )
    for label, p in zip(keys, pts):
        arr = undo(p, cfg)
        delta = np.linalg.norm(arr - data, axis=1)
        records["expressionMovementMm"][label] = {
            tag: round(float(delta[np.isin(idx, ids)].max()), 3)
            for tag, ids in areas.items()
        }
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for mat in bpy.data.materials:
        mat.name = tidy(mat.name)
        if mat.node_tree:
            for node in mat.node_tree.nodes:
                node.name = tidy(node.name)
                if node.label:
                    node.label = tidy(node.label)
    for img in bpy.data.images:
        if img.source != "FILE":
            continue
        assert img.packed_file, img.name
        img.name = (
            tidy(img.name).replace("Art_Face", "Portrait").replace("Art_Hair", "Temple")
        )
        if P(img.name).name != img.name:
            raise ValueError("Unexpected image name")
        (scratch / "textures" / img.name).write_bytes(img.packed_file.data)
        img.filepath = "//textures/" + img.name
        for entry in img.packed_files:
            entry.filepath = img.filepath
    for a in bpy.data.texts:
        bpy.data.texts.remove(a)
    for c in bpy.data.collections:
        c.name = tidy(c.name)
    for lib in bpy.data.libraries:
        raise ValueError(lib.name)
    bpy.context.view_layer.objects.active = face
    face.select_set(True)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            sp = area.spaces.active
            v = sp.region_3d
            v.view_location = (
                0.0,
                -0.001,
                (1000 + cfg["stretch"] + cfg["platform"] + cfg["crownScale"] * 110)
                * 0.001,
            )
            v.view_rotation = Quaternion((0.70710678, 0.70710678, 0.0, 0.0))
            v.view_distance = 0.48
            v.view_perspective = "ORTHO"
            sp.shading.type = "SOLID"
            sp.shading.light = "FLAT"
            sp.shading.color_type = "TEXTURE"
            sp.overlay.show_overlays = False
    records["objects"] = sorted(o.name for o in bpy.context.scene.objects)
    records["images"] = {
        i.name: dict(
            size=i.size[:], sha256=hashlib.sha256(i.packed_file.data).hexdigest()
        )
        for i in bpy.data.images
        if i.packed_file
    }
    face["portrait_proportions"] = json.dumps(cfg)
    face["character"] = n
    face["source_version"] = 2
    target = P("native.blend").resolve()
    if bpy.data.use_autopack:
        bpy.ops.file.autopack_toggle()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(target), compress=True, relative_remap=False
    )
    print("WROTE HEAD", target.name, target.stat().st_size, flush=True)
    records["sourceSha256"] = sha(target)
    records["original"] = CATALOG[n]
    save(P("native.json"), records)
    examine(target, P("native.json"), P("reference"), False)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so verification is active.")
    with tempfile.TemporaryDirectory(prefix="p2v-source-") as tmp:
        make(sys.argv[1], P(sys.argv[2]).resolve(), P(tmp))
