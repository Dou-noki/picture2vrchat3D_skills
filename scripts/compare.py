"""Check exported face coordinates, UV and textures against the external original GLB."""

from pathlib import Path
import numpy as np
import hashlib
import json
import argparse


def glb(f):
    d = f.read_bytes()
    json_size = int.from_bytes(d[12:16], "little")
    doc = json.loads(d[20 : 20 + json_size])
    o = next(o for o in doc["meshes"] if o["name"] == "Body")
    prims = o["primitives"]

    def load(i):
        a = doc["accessors"][i]
        dim = {"VEC3": 3, "VEC2": 2, "VEC4": 4, "SCALAR": 1}[a["type"]]

        def view(item, ct, count, ncols):
            b = doc["bufferViews"][item["bufferView"]]
            type0 = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[ct]
            step = np.dtype(type0).itemsize
            return np.ndarray(
                (count, ncols),
                type0,
                buffer=d,
                offset=28 + json_size + b.get("byteOffset", 0) + item.get("byteOffset", 0),
                strides=(b.get("byteStride", step * ncols), step),
            ).copy()

        v = (
            view(a, a["componentType"], a["count"], dim)
            if "bufferView" in a
            else np.zeros((a["count"], dim), "f")
        )
        if "sparse" in a:
            s = a["sparse"]
            idx = view(s["indices"], s["indices"]["componentType"], s["count"], 1)
            v[idx.ravel()] = view(s["values"], 5126, s["count"], dim)
        return v

    return prims, load, o.get("extras", {}).get("targetNames", []), doc, d, json_size


def sample(f):
    prims, load, keys, doc, d, json_size = glb(f)
    if len(prims) != 2 or len(keys) != len(set(keys)) or "Basis" in keys:
        raise ValueError(
            "Review the Body mesh / effect material groups and shape names."
        )
    data = {"keys": np.asarray(["Basis"] + keys)}
    for j, i in enumerate(prims):
        attr = i["attributes"]
        key = "m" + str(j)
        data[key + "_index"] = load(i["indices"]).ravel()
        data[key + "_uv"] = load(attr["TEXCOORD_0"])
        data[key + "_points"] = np.stack(
            [load(attr["POSITION"])] + [load(z["POSITION"]) for z in i["targets"]]
        )
        tex = doc["materials"][i["material"]]["pbrMetallicRoughness"][
            "baseColorTexture"
        ]["index"]
        src = doc["textures"][tex]["source"]
        view = doc["bufferViews"][doc["images"][src]["bufferView"]]
        start = 28 + json_size + view.get("byteOffset", 0)
        data[key + "_map"] = np.array(
            hashlib.sha256(d[start : start + view["byteLength"]]).hexdigest()
        )
    return data


def compare(path, route, strict=False, report=None):
    role = route.stem
    if path.resolve() == route.resolve():
        raise ValueError("Compare the new export against a separate original GLB.")
    out = {
        "case": role,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "reference": hashlib.sha256(route.read_bytes()).hexdigest(),
        "space": "GLB, expanded by triangle indices. Errors in millimeters. Includes body scale.",
        "parts": {},
    }
    new = sample(path)
    ref = sample(route)
    a, b = list(ref["keys"]), list(new["keys"])
    if set(a) != set(b):
        raise ValueError("Missing or renamed expression: " + str(set(a) ^ set(b)))
    for j, layer in enumerate(("face", "overlay")):
        k = "m" + str(j)
        old, now = ref[k + "_index"], new[k + "_index"]
        uv = ref[k + "_uv"][old]
        uv1 = new[k + "_uv"][now]
        same = bool(np.array_equal(uv, uv1))
        desc = out["parts"][layer] = {
            "sameIndexedUV": same,
            "sameTextureBytes": bool(new[k + "_map"] == ref[k + "_map"]),
            "corners": len(now),
        }
        if not same:
            continue
        orig, current = ref[k + "_points"].astype("f8"), new[k + "_points"].astype("f8")
        orig[1:] += orig[0]
        current[1:] += current[0]
        dev = {}
        for i, label in enumerate(a):
            err = np.linalg.norm(orig[i, old] - current[b.index(label), now], axis=1)
            if not np.isfinite(err).all():
                raise ValueError("Non-finite position in " + label)
            dev[str(label)] = round(float(err.max()) * 1e3, 8)
        desc["maxMmByPose"] = dev
    out["matchesApprovedFace"] = all(
        v["sameIndexedUV"]
        and v["sameTextureBytes"]
        and max(v["maxMmByPose"].values()) < 0.002
        for v in out["parts"].values()
    )
    if report:
        report.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", "utf8")
    print(
        role,
        "reference check",
        out["matchesApprovedFace"],
        len(a) - 1,
        "keys, max errors mm",
        *[
            max(v.get("maxMmByPose", {"unknown": -1}).values())
            for v in out["parts"].values()
        ],
    )
    if strict and not out["matchesApprovedFace"]:
        raise SystemExit(
            "Face geometry, UV or texture differs. Inspect the comparison and render before acceptance."
        )
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("file", type=Path)
    ap.add_argument("--original", type=Path, required=True)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--report", type=Path)
    args = ap.parse_args()
    compare(args.file, args.original, args.strict, args.report)
