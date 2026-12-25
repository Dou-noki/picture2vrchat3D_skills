"""Use the packed portrait mesh, UVs and final expression shapes in author space."""


def load_portrait():
    src = Path("native.blend").resolve()
    meta = json.loads(Path("native.json").read_text("utf8"))
    if meta["character"] != spec["style"]:
        raise ValueError("Source head and style must match")
    if (
        not spec["identity"]["face"].get("editedSource")
        and hashlib.sha256(src.read_bytes()).hexdigest() != meta["sourceSha256"]
    ):
        raise ValueError(
            "Unexpected head source. Record intentional local sculpting in identity.face.editedSource."
        )
    with bpy.data.libraries.load(str(src), link=False) as (pool, load):
        load.objects = ["Body", "Hair", "Hair_Base"]
    objs = load.objects
    if any(o is None for o in objs):
        raise ValueError("Required portrait meshes missing")
    for o in objs:
        o.parent = None
        o.matrix_basis = Matrix.Identity(4)
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.parent = arm
        bpy.context.collection.objects.link(o)
        for m in o.modifiers:
            if m.type == "ARMATURE":
                m.object = arm
        if o.vertex_groups.get("Hair_Root"):
            o.vertex_groups["Hair_Root"].name = "Head"
        for mat in o.data.materials:
            for node in mat.node_tree.nodes:
                if node.type != "TEX_IMAGE":
                    continue
                im = node.image
                if not im.packed_file:
                    raise ValueError("Missing native map " + im.name)
                im.filepath = "//textures/" + im.name
                for file in im.packed_files:
                    file.filepath = im.filepath
    # Full source is kept for studying the hairstyle. Only the head, temple hair
    # and underlying hair are loaded. The visible fringe and long hair are rebuilt.
    f = objs[0]
    mesh = f.data
    assert len(mesh.vertices) == meta["vertices"] and len(mesh.loops) == meta["uvLoops"]
    uv = np.empty(2 * len(mesh.loops), np.float32)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    assert (
        hashlib.sha256(uv.tobytes()).hexdigest() == meta["uvSha256"]
    ), "UVs differ from the source"
    labels = np.empty(len(mesh.vertices), np.int32)
    mesh.attributes["portrait_piece"].data.foreach_get("value", labels)
    raw = meta["sourceScale"]

    def undo(v):
        x, y, z = v.reshape(-1, 3).astype(float).T * 10
        y = y - raw["stretch"] - raw["platform"]
        a, b = x, y
        for _ in range(10):
            t = np.clip((b - 998.0) / 43.0, 0.0, 1.0) * np.clip(
                (180.0 - abs(a)) / 40.0, 0.0, 1.0
            )
            scale = 1.0 - (1.0 - raw["crownScale"]) * t * t * (3.0 - 2.0 * t)
            a = x / scale
            b = 1000.0 + (y - 1000.0) / scale
        return np.stack([a, b, (z + 38.0) / scale - 38.0], axis=1)

    for o in objs:
        vs = o.data.vertices
        coords = np.empty(len(vs) * 3, dtype="f")
        vs.foreach_get("co", coords)
        vs.foreach_set("co", (undo(coords).astype("f") * 0.1).ravel())
        if o.data.shape_keys:
            for key in o.data.shape_keys.key_blocks:
                key.data.foreach_set("co", (undo(read(key)).astype("f") * 0.1).ravel())
                key.value = 0.0
        o.data.update()
    # The source is editable in Blender. The face and temple atlases can also be
    # replaced in a working copy, preserving all UVs and structural masks.
    for role, o, material_name in [
        ("portraitMap", f, "Studio_Face"),
        ("templeMap", objs[1], "Studio_Hair"),
    ]:
        pick = portrait_cfg.get(role, "")
        if not pick:
            continue
        fn = (dest / pick).resolve()
        assert dest in fn.parents and fn.is_file()
        mat = next(m for m in o.data.materials if m.name == material_name)
        node = next(
            nd
            for nd in mat.node_tree.nodes
            if nd.type == "TEX_IMAGE" and nd.image.colorspace_settings.name == "sRGB"
        )
        im = bpy.data.images.load(str(fn), check_existing=False)
        assert tuple(im.size) == tuple(node.image.size), "Keep the atlas dimensions"
        im.pack()
        im.filepath = "//textures/" + fn.name
        for file in im.packed_files:
            file.filepath = im.filepath
        node.image = im
    return f, labels, meta


face, faceIsland, reference = load_portrait()
