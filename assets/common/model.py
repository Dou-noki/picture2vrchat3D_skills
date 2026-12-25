"""Generate a character in a factory-empty scene. Authoring in millimetres, Y up, Z forward."""

from pathlib import Path
import sys, os, json, math, struct, hashlib, zlib
from math import sin, cos, pi, sqrt
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
import bpy
from mathutils import Vector, Matrix


def unpack_portrait():
    # When appending a packed image Blender tries to refresh its packed bytes from
    # the local path. Restore just those sources from the working head first.
    meta = json.loads(Path("native.json").read_text("utf8"))
    bpy.ops.wm.open_mainfile(
        filepath=str(Path("native.blend").resolve()), load_ui=False, use_scripts=False
    )
    out = Path("textures")
    out.mkdir(exist_ok=True)
    for n in (
        "Portrait.png",
        "Studio_Face_Effect.png",
        "Studio_Face_Effect_Clipping.png",
        "Temple.png",
        "Studio_Hair_Clipping.png",
    ):
        img = bpy.data.images[n]
        if not img.packed_file:
            raise ValueError("Pack the local material " + n + " before building")
        raw = img.packed_file.data
        target = out / n
        if (
            target.exists()
            and target.read_bytes() != raw
            and hashlib.sha256(target.read_bytes()).hexdigest()
            != meta["images"][n]["sha256"]
        ):
            raise ValueError(
                "Move your modified texture outside the auto-extracted textures directory: "
                + n
            )
        target.write_bytes(raw)


unpack_portrait()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.preferences.edit.use_global_undo = False
dest = Path.cwd().parent
spec = json.loads((dest / "design.json").read_text("utf8"))
name = spec["name"]
portrait_cfg = spec["identity"]["face"]
cfg = spec["body"]


def include(p):
    if Path(p).name != p or not p.endswith(".py"):
        raise ValueError(p)
    exec(compile(Path(p).read_text(encoding="utf8"), p, "exec"), globals())


def ramp(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3.0 - 2.0 * t)


def read(key):
    a = np.empty(len(key.data) * 3, np.float32)
    key.data.foreach_get("co", a)
    return a


def png(path, arr):
    rgb = np.clip(arr + 0.5, 0, 255).astype("uint8")
    h, w, _ = rgb.shape

    def chunk(k, b):
        return struct.pack("!I", len(b)) + k + b + struct.pack("!I", zlib.crc32(k + b))

    Path(path).write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack("!IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + v.tobytes() for v in rgb), 7))
        + chunk(b"IEND", b"")
    )


def material(k, col="ffffff", tex=None, double=True, metal=0):
    m = bpy.data.materials.get(k) or bpy.data.materials.new(k)
    m.use_nodes = True
    tree = m.node_tree
    tree.nodes.clear()
    out = tree.nodes.new("ShaderNodeOutputMaterial")
    out.location = (470, 145)
    bs = tree.nodes.new("ShaderNodeBsdfPrincipled")
    bs.location = (115, 145)
    bs.inputs["Metallic"].default_value = metal
    bs.inputs["Roughness"].default_value = 0.36 if metal else 0.73
    tree.links.new(bs.outputs[0], out.inputs["Surface"])
    srgb = np.asarray(list(bytes.fromhex(col.strip("#")))) / 255
    rgb = list(
        np.where(srgb < 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
    ) + [1.0]
    bs.inputs["Base Color"].default_value = rgb
    m.diffuse_color = rgb
    if tex:
        tn = tree.nodes.new("ShaderNodeTexImage")
        tn.location = (-450, 400)
        pic = bpy.data.images.load(str(Path(tex).resolve()), check_existing=True)
        if not pic.packed_file:
            pic.pack()
        pic.filepath = "//art/" + Path(tex).name
        tn.image = pic
        tree.links.new(tn.outputs[0], bs.inputs["Base Color"])
    m.use_backface_culling = not double
    return m


include("surface.py")
include("foundation.py")
include("ribbons.py")
include("couture.py")
include("anatomy.py")
include("portrait.py")
include("mimic.py")
include("headfit.py")
include("fringe.py")
for fn in spec["layers"]:
    include(fn)


def shape(coords):
    p = coords.reshape((-1, 3)).copy()
    x, y, z = p.T
    factor = ramp(99.8, 104.1, y) * ramp(18.0, 14.0, np.abs(x))
    scale = 1.0 - (1.0 - cfg["crownScale"]) * factor
    x *= scale
    z[:] = (z + 3.8) * scale - 3.8
    y[:] = (
        (y - 100.0) * scale
        + 100.0
        + 0.1
        * (cfg["platform"] + cfg["stretch"] * np.clip((y - 16.0) / 54.0, 0.0, 1.0))
    )
    return p.reshape(coords.shape)


for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        continue
    vs = o.data.vertices
    a = np.empty(3 * len(vs), np.float32)
    vs.foreach_get("co", a)
    if spec["style"] == "Gemini" and o.name.startswith(
        ("Art_Veil", "Studio_Mantle", "Art_Corona", "Art_CometTie")
    ):
        x, y, z = a.reshape(-1, 3).T
        z -= 9.1 * ramp(93.0, 62.0, y) + 1.5 * ramp(93.0, 66.0, y) * ramp(
            17.0, 2.0, abs(x)
        )
    vs.foreach_set("co", shape(a))
    if o.data.shape_keys:
        for key in o.data.shape_keys.key_blocks:
            key.data.foreach_set("co", shape(read(key)))
    o.data.update()
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
snapshot = [(b.name, vec(b.head), vec(b.tail), b.roll) for b in arm.data.edit_bones]
for key, h, t, r in snapshot:
    b = arm.data.edit_bones[key]
    b.head = shape(h)
    b.tail = shape(t)
    b.roll = r
bpy.ops.object.mode_set(mode="OBJECT")
convert = Matrix.Rotation(pi / 2, 4, "X") @ Matrix.Scale(0.01, 4)
arm.data.transform(convert)
for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        continue
    o.data.transform(convert, shape_keys=True)
    o.data.update()
for req in spec["required"]:
    if not any(o.name.startswith(req) for o in bpy.context.scene.objects):
        raise ValueError(req)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        sp = area.spaces.active
        sp.region_3d.view_location = (0, 0.023, 0.68)
        sp.region_3d.view_distance = 2.46
        sp.region_3d.view_rotation = (0.7071068, 0.7071068, 0, 0)
        sp.region_3d.view_perspective = "ORTHO"
        sp.overlay.show_overlays = False
        sp.shading.color_type = "TEXTURE"
        sp.shading.light = "FLAT"
arm.select_set(False)
bpy.context.view_layer.objects.active = face
for pool in [bpy.data.materials, bpy.data.images, bpy.data.meshes]:
    for block in list(pool):
        if block.users == 0:
            pool.remove(block)
bpy.ops.wm.save_as_mainfile(filepath=str(dest / (name + "_全身.blend")), compress=True)
bpy.ops.export_scene.gltf(
    filepath=str(dest / (name + "_全身.glb")),
    export_format="GLB",
    export_animations=False,
    export_morph=True,
    export_morph_normal=False,
    export_morph_tangent=False,
    export_try_sparse_sk=True,
    export_all_influences=False,
    export_yup=True,
    export_rest_position_armature=True,
)
