"""Open the packed document and separately import the GLB with Blender."""

import json
import bpy
from pathlib import Path

cfg = json.loads(Path("../design.json").read_text("utf8"))
stem = Path("..") / (cfg["name"] + "_全身")


def audit():
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    arms = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
    assert len(arms) == 1
    assert len(arms[0].data.bones) > 60
    keys = max(
        len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0 for o in meshes
    )
    assert keys >= 37 and len(meshes) >= 6, (keys, len(meshes))
    for k in cfg["required"]:
        assert any(o.name.startswith(k) for o in meshes), k
    missing = [
        o.name for o in meshes if not any(m.type == "ARMATURE" for m in o.modifiers)
    ]
    assert not missing, missing
    return dict(meshes=len(meshes), bones=len(arms[0].data.bones), keys=keys)


bpy.ops.wm.open_mainfile(
    filepath=str(stem.with_suffix(".blend").resolve()), load_ui=False, use_scripts=False
)
out = dict(blend=audit())
assert out["blend"]["keys"] >= 38
body = bpy.data.objects["Body_base"]
# Fail on misplaced handedness or a late-bound digit closure before opening the preview.
found = set()
for v in body.data.vertices:
    x = v.co.x
    if abs(x) < 0.31:
        continue
    for w in v.groups:
        if w.weight < 0.05:
            continue
        n = body.vertex_groups[w.group].name
        assert n.endswith(".L" if x > 0 else ".R"), (n, x)
        found.add(n)
for side in (".L", ".R"):
    for f in ("Index", "Middle", "Ring", "Little", "Thumb"):
        for joint in ("Proximal", "Intermediate", "Distal"):
            assert f + joint + side in found, f + joint + side
out["fingersChecked"] = 10
unpacked = [
    b.name
    for b in bpy.data.images
    if b.source == "FILE" and b.users and not b.packed_file
]
assert not unpacked, unpacked
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(
    disable_bone_shape=True, filepath=str(stem.with_suffix(".glb").resolve())
)
out["glb"] = audit()
Path("qa/external.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2), "utf8"
)
print("EXTERNAL", out)
