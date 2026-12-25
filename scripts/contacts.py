"""Generic diagnostic for pairs of skinned surfaces. No project-specific groups."""

import argparse
import sys
import subprocess
import json
import hashlib
import re
import itertools
import os
import struct
from pathlib import Path


def cli():
    import kit

    arg = argparse.ArgumentParser()
    arg.add_argument("project", type=Path)
    arg.add_argument(
        "--pairs",
        nargs="+",
        default=[],
        help="Full regular expressions, separated by @, without Art_ or Studio_",
    )
    arg.add_argument(
        "--steps",
        type=int,
        default=3,
        choices=range(0, 10),
        help="In-between samples per pose pair. Zero checks named poses only.",
    )
    arg.add_argument("--strict", action="store_true")
    opt = arg.parse_args()
    d = opt.project.resolve() / "工程"
    if not (d.parent / "design.json").is_file():
        arg.error("Expected a built project.")
    env = kit.env()
    if opt.pairs:
        subprocess.run(
            [
                "node",
                str(Path(__file__).with_name("skin_probe.mjs").resolve()),
                str(opt.steps),
            ],
            check=True,
            cwd=d,
            env=env,
        )
    subprocess.run(
        [
            kit.interpreter(),
            "-X",
            "utf8",
            "-u",
            str(Path(__file__).resolve()),
            "--worker",
            str(int(opt.strict)),
            *opt.pairs,
        ],
        check=True,
        cwd=d,
        env=env,
    )


if "--worker" not in sys.argv:
    cli()
    sys.exit(0)
os.environ["OPENBLAS_NUM_THREADS"] = "1"
import bpy  # noqa: F401, E402  # registers mathutils in standalone Python before the BVH import
from mathutils.bvhtree import BVHTree  # noqa: E402
import numpy as np  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

cfg = json.loads(Path("../design.json").read_text("utf8"))
data = Path("../" + cfg["name"] + "_全身.glb").read_bytes()
n = struct.unpack_from("<I", data, 12)[0]
doc = json.loads(data[20 : 20 + n])
buf = memoryview(data)[28 + n :]


def acc(i):
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    assert not v.get("byteStride") and "sparse" not in a
    size = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dtype = {5121: "B", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    values = np.frombuffer(
        buf,
        dtype=dtype,
        offset=v.get("byteOffset", 0) + a.get("byteOffset", 0),
        count=a["count"] * size,
    ).reshape(-1, size)
    if a.get("normalized"):
        return values / np.iinfo(values.dtype).max
    return values


def build(A, F):
    ids, ff = np.unique(F.ravel(), return_inverse=True)
    return BVHTree.FromPolygons(
        A[ids].tolist(), ff.reshape(-1, 3).tolist(), all_triangles=True, epsilon=0.0
    )


def overlap(a, f, bb, g):
    # Narrow phase only on triangles intersecting both local envelopes.
    aa = a[f]
    b = bb[g]
    bm = b.min(1)
    bx = b.max(1)
    lo = aa.min(1)
    hi = aa.max(1)
    ir = np.flatnonzero(((bm < hi.max(0)) & (bx > lo.min(0))).all(1))
    if len(ir) == 0:
        return None
    bm = bm[ir]
    bx = bx[ir]
    il = np.flatnonzero(((lo < bx.max(0)) & (hi > bm.min(0))).all(1))
    if not len(il):
        return None
    v = build(a, f[il]).overlap(build(bb, g[ir]))
    if not v:
        return None
    m = np.array(v)
    return np.unique(il[m[:, 0]]), np.unique(ir[m[:, 1]])


def bbox(x):
    return np.round(
        np.stack([x.min(axis=0), x.max(axis=0)]).astype(float) * 1000, 1
    ).tolist()


def read(p):
    return json.loads(Path(p).read_text("utf8"))


names = [doc["nodes"][i]["name"].replace(".", "") for i in doc["skins"][0]["joints"]]
mesh = {}
for mo in doc["meshes"]:
    name = mo["name"].removeprefix("Art_").removeprefix("Studio_")
    mat, ps, fs, js, ws = [], [], [], [], []
    for p in mo["primitives"]:
        color = doc["materials"][p["material"]]["name"]
        a = p["attributes"]
        v = acc(a["POSITION"])
        mat.append(color)
        f = acc(p["indices"]).reshape(-1, 3).astype(np.int32)
        fs.append(f + sum(map(len, ps)))
        ps.append(v)
        js.append(acc(a["JOINTS_0"]))
        ws.append(acc(a["WEIGHTS_0"]))
    pts = np.concatenate(ps)
    if name in mesh:
        raise ValueError("Duplicate name " + name)
    mesh[name] = (
        np.column_stack((pts, np.ones(len(pts), np.float32))),
        np.concatenate(fs),
        np.concatenate(js),
        np.concatenate(ws),
    )


def positions(pose):
    t = (
        np.asarray([pose[k] for k in names], np.float32)
        .reshape(-1, 4, 4)
        .transpose(0, 2, 1)[:, :3]
    )
    pts = {}
    for k, (p, f, j, w) in mesh.items():
        m = np.einsum("vabc,va->vbc", t[j], w)
        pts[k] = np.einsum("vij,vj->vi", m, p)
    return pts


if len(sys.argv) == 3:
    print(", ".join(sorted(mesh)))
    sys.exit(0)
report = read("qa/contact-poses.json")
digest = hashlib.sha256(data).hexdigest()
assert report["sha256"] == digest
pairs = []
for pair in sys.argv[3:]:
    left, right = pair.split("@")
    possible = [
        (x, y)
        for x, y in itertools.product(mesh, repeat=2)
        if x != y and re.fullmatch(left, x) and re.fullmatch(right, y)
    ]
    if not possible:
        raise ValueError(
            "No distinct mesh pair matches " + pair + " in " + str(sorted(mesh))
        )
    for x, y in possible:
        if (x, y) not in pairs and (y, x) not in pairs:
            pairs.append((x, y))

lookup = {}
used = set(itertools.chain.from_iterable(pairs))
for label in mesh:
    p = mesh[label][0]
    lookup[label] = cKDTree(p[:, :3])


def verify(P, samples):
    worst = 0.0
    valid = 0
    for a, b in samples:
        errors = []
        for key, tree in lookup.items():
            rows = tree.query_ball_point(a, 1.0e-6)
            if rows:
                errors.append(
                    np.linalg.norm(P[key][rows] - np.asarray(b), axis=1).min()
                )
        if errors:
            valid += 1
            worst = max(worst, min(errors) * 1000)
    if not valid or worst > 0.05:
        raise ValueError(("Skinned positions differ from browser", valid, worst))
    return valid, worst


records = {}
maxerr = 0
verts = 0
for mode, pose in report["frames"].items():
    pts = positions(pose["skin"])
    count, error = verify(pts, pose["samples"])
    maxerr = max(maxerr, error)
    verts += count
    hits = {}
    boxes = {k: (pts[k].min(0), pts[k].max(0)) for k in used}
    for left, right in pairs:
        a, f = pts[left], mesh[left][1]
        b, g = pts[right], mesh[right][1]
        lo, hi = boxes[left]
        bot, top = boxes[right]
        if np.any(hi < bot) or np.any(top < lo):
            continue
        r = overlap(a, f, b, g)
        if r is None:
            continue
        i, j = r
        hits[left + " x " + right] = dict(
            triangles=[len(i), len(j)], boundsMM=bbox(a[f[i]].reshape(-1, 3))
        )
    records[mode] = hits
contacts = sum(bool(v) for v in records.values())
out = dict(
    sha256=digest,
    pairs=pairs,
    frames=len(records),
    contactFrames=contacts,
    checkedVertices=verts,
    maxErrorMM=float(maxerr),
    results=records,
)
Path("qa/contacts.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), "utf8"
)
print(
    len(pairs), "pairs,", contacts, "frames with contacts of", len(records), "checked."
)
print(
    "See qa/contacts.json. Inspect intentional joins separately. Neutral geometry, no facial or corrective morphs."
)
if contacts and sys.argv[2] == "1":
    raise SystemExit("Surface intersections detected")
