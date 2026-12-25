"""Portable picture2vrchat3D_skills command line. Always build into a separate project."""

import argparse
import json
import sys
import shutil
import subprocess
import re
import reference
import os
from pathlib import Path
import kit
from kit import ROOT, ASSETS, DIR, read, sha

DES = ASSETS / "designs"
STYLES = tuple(reference.CATALOG)


def text(p):
    return p.read_text(encoding="utf-8-sig")


def write(p, s):
    p.write_text(s, encoding="utf-8", newline="\n")


def save(p, x):
    write(p, json.dumps(x, ensure_ascii=False, indent=2) + "\n")


def require(x, msg):
    if not x:
        raise SystemExit(msg)


def valid(name):
    require(
        re.fullmatch(r"[\w-]{1,50}", name)
        and name.upper() not in ["CON", "PRN", "AUX", "NUL"],
        "Use a short name with letters, digits, _ or -",
    )
    return name


def check_dir(p):
    require(
        p != ROOT and ROOT not in p.parents,
        "Use a project directory outside the extracted skill.",
    )


def exec_in(folder, args, log=None):
    args = [str(x) for x in args]
    print(">", *args, flush=True)
    if log:
        path = folder / "qa" / log
        with path.open("w", encoding="utf8") as f:
            x = subprocess.run(
                args, cwd=folder, env=kit.env(), stdout=f, stderr=subprocess.STDOUT
            )
        if x.returncode:
            raise SystemExit(text(path)[-1800:] + "\nDetails in " + str(path))
    else:
        subprocess.run(args, cwd=folder, env=kit.env(), check=True)


def validate_image(path):
    if not path.is_file():
        raise SystemExit("Missing design image: " + str(path))
    with path.open("rb") as f:
        h = f.read(16)
    ok = {
        ".png": h.startswith(b"\x89PNG\r\n\x1a\n"),
        ".jpeg": h.startswith(b"\xff\xd8\xff"),
        ".jpg": h.startswith(b"\xff\xd8\xff"),
        ".webp": h.startswith(b"RIFF") and h[8:12] == b"WEBP",
    }
    require(
        ok.get(path.suffix.lower()), "Expected a real PNG, JPG or WebP: " + str(path)
    )


def init(folder, style, name, source, refs=None):
    valid(name)
    check_dir(folder)
    require(
        not folder.exists() or not any(folder.iterdir()),
        "Choose an empty project directory.",
    )
    template = DES / style
    spec = read(template / "design.json")
    if refs:
        require(
            name.casefold() not in {k.casefold() for k in STYLES},
            "Choose a unique character name.",
        )
        require(
            all(
                p.is_file() and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
                for p in refs
            ),
            "Use PNG, JPEG or WebP.",
        )
        spec["identity"]["read"] = {}
        spec["identity"]["study"] = {
            **dict.fromkeys(("contour", "iris", "expression"), ""),
            "frame": spec["identity"]["study"]["frame"],
        }
        spec["presentation"] = {k: "" for k in ("source", "motif", "emblem", "dark")}
        spec["presentation"]["palette"] = []
        spec["identity"]["hair"]["why"] = ""
        spec["identity"]["hair"]["part"] = ""
        spec["surfaceTest"] = {"steps": 3, "pairs": ["Fringe_(ink|crown|lining)@Body"]}
        spec["brief"] = {
            "palette": spec["brief"]["palette"],
            **dict.fromkeys(("face", "hair", "back", "clothes", "poses"), ""),
        }
        spec["name"] = name
    else:
        refs = [source / key for key in reference.ART[:2] if (source / key).is_file()]
        require(refs, "Replaying a release needs its design sheets in 03_设计图.")
    for art in refs:
        validate_image(art)
    require(
        folder != source and source not in folder.parents,
        "Keep the reference read-only.",
    )
    require(
        kit.PY.exists() or os.environ.get("BPY"), "Run python scripts/setup.py first."
    )

    d = folder / "工程"
    for x in ["qa", "art"]:
        (d / x).mkdir(parents=True, exist_ok=True)
    for src in (ASSETS / "common", template):
        for p in sorted(src.iterdir()):
            if p.is_file() and p.suffix != ".json":
                shutil.copyfile(p, d / p.name)
    reference.install_web(d / "vendor")
    for key in reference.CATALOG[style]:
        if key.endswith(".png"):
            shutil.copyfile(source / key, d / Path(key).name)
    (folder / "refs").mkdir()
    spec["references"] = []
    for i, ref in enumerate(refs, 1):
        rel = "refs/%02d%s" % (i, ref.suffix.lower())
        shutil.copyfile(ref, folder / rel)
        spec["references"].append(dict(path=rel, sha256=sha(folder / rel)))
    if name != style:
        p = d / "page.html"
        write(
            p,
            text(p)
            .replace(style, name)
            .replace("双子星　/　", "")
            .replace("霜翼　/　", ""),
        )
    spec["source"] = {"style": style, "fingerprints": reference.CATALOG[style]}
    save(folder / "design.json", spec)
    exec_in(
        d,
        [
            kit.interpreter(),
            "-B",
            "-X",
            "utf8",
            DIR / "import_reference.py",
            style,
            source,
        ],
        "source.log",
    )
    exec_in(
        d,
        ["node", DIR / "capture-original.mjs", source / "互动预览.html"],
        "reference.log",
    )
    for key in reference.ART:
        if (source / key).is_file():
            validate_image(source / key)
            shutil.copyfile(source / key, d / "reference" / Path(key).name)
    print(
        "Ready", folder, "— inspect 工程/reference/eyes.jpg, uv.html and native.blend."
    )


def lint(folder, spec):
    name = valid(spec["name"])
    style = spec["style"]
    require(style in STYLES, "Unknown base recipe.")
    ref = read(DES / style / "design.json")
    d = folder / "工程"
    for r in spec["references"]:
        p = (folder / r["path"]).resolve()
        require(
            folder in p.parents and p.is_file() and sha(p) == r["sha256"],
            "Check source art " + str(p),
        )
    require(spec["references"], "No input sheets.")
    require(
        all(
            isinstance(k, str)
            and Path(k).name == k
            and (d / k).is_file()
            and k.endswith(".py")
            for k in spec["layers"]
        ),
        "Review design.layers",
    )
    hair = spec["identity"]["hair"]
    face = spec["identity"]["face"]
    require(
        len(hair["ramp"]) == 9
        and all(re.fullmatch(r"[0-9a-fA-F]{6}", c) for c in hair["ramp"]),
        "Expected 9 six-digit hair tones.",
    )
    require(
        hair["mode"] == "replace" and len(hair["locks"]) >= 1,
        "Prepare the fringe paths.",
    )
    require(
        len({x["id"] for x in hair["locks"]}) == len(hair["locks"]),
        "Lock ids must be unique.",
    )
    visual = spec.get("presentation", {})
    require(
        all(
            str(visual.get(k, "")).strip()
            for k in ("source", "motif", "emblem", "dark")
        )
        and len(visual.get("palette", [])) >= 3,
        "Plan the background, top-left character mark, palette and dark theme in presentation.",
    )
    require(
        len(face["aperture"]) == 2 and all(x > 0 for x in face["aperture"]),
        "Use two positive eye scale factors.",
    )
    study = spec["identity"].get("study", {})
    require(
        all(str(study.get(k, "")).strip() for k in ("contour", "iris", "expression"))
        and len(study.get("frame", [])) == 2,
        "Study the source head, eyes and expressions, then complete identity.study.",
    )
    require(
        (d / "native.blend").is_file() and (d / "native.json").is_file(),
        "Missing editable head source.",
    )
    meta = read(d / "native.json")
    require(
        meta["character"] == style
        and meta["original"]
        == spec["source"]["fingerprints"]
        == reference.CATALOG[style]
        and spec["source"]["style"] == style,
        "Check source provenance.",
    )
    require(
        face.get("editedSource") or sha(d / "native.blend") == meta["sourceSha256"],
        "Check local portrait sculpt and editedSource notes.",
    )
    require(
        all(
            (d / "reference" / v).is_file()
            for v in ("eyes.jpg", "front.jpg", "uv.html")
        ),
        "Missing reference study. Run init again in a fresh folder.",
    )
    if name != style:

        def web_motif(p, pattern):
            matched = re.search(pattern, text(p), re.S | re.I)
            return re.sub(r"\s+", "", matched.group()) if matched else None

        for motif, pattern in (
            ("header emblem", r"<header\b[^>]*>\s*<svg\b.*?</svg>"),
            ("scene ornament", r'<svg\b[^>]*id=["\x27]field["\x27].*?</svg>'),
        ):
            original = web_motif(DES / style / "page.html", pattern)
            if original and web_motif(d / "page.html", pattern) == original:
                require(
                    visual.get("sharedMotifReason"),
                    "Redesign " + motif + " in page.html using the input sheet.",
                )
        require(
            spec["identity"]["read"]
            and hair["why"].strip()
            and hair["part"].strip()
            and all(
                spec["brief"][k].strip()
                for k in ["face", "hair", "clothes", "poses", "back"]
            ),
            "Complete the reference analysis, fringe parting and brief first.",
        )
        require(
            any(
                face[k] != ref["identity"]["face"][k]
                for k in (
                    "section",
                    "aperture",
                    "spacing",
                    "tilt",
                    "lift",
                    "browRise",
                    "browArch",
                    "forward",
                )
            )
            or face.get("editedSource")
            or spec["identity"]["read"].get("sameFaceReason"),
            "Fit the portrait to the new design or explain the shared geometry.",
        )
        require(
            [x["path"] for x in hair["locks"]]
            != [x["path"] for x in ref["identity"]["hair"]["locks"]],
            "Design the locks from the new silhouette.",
        )
        require(
            any(
                not (DES / style / k).exists() or sha(d / k) != sha(DES / style / k)
                for k in spec["layers"]
            ),
            "Create or reshape the silhouette modules.",
        )
    test = spec.get("surfaceTest", {})
    require(
        test.get("pairs") and all(x.count("@") == 1 for x in test["pairs"]),
        "Set surfaceTest.pairs in design.json.",
    )
    require(
        type(test.get("steps")) is int and 1 <= test["steps"] <= 9,
        "Include transitions: use 1–9 intermediate samples, normally 3.",
    )


def build(folder, quick=False):
    check_dir(folder)
    s = read(folder / "design.json")
    # A previous successful check is not evidence for the next export.
    status = folder / "工程/qa/status.json"
    save(status, {"state": "draft" if quick else "incomplete"})
    lint(folder, s)
    d = folder / "工程"
    py = kit.interpreter()
    exec_in(d, ["node", "fringe.mjs"], "paint.log")
    exec_in(d, [py, "-X", "utf8", "-u", "model.py"], "render.log")
    exec_in(d, ["node", "pack.mjs"])
    # Match each set of bangs to the actual face sampled during this build.
    face_hash = read(d / "qa/face-first.json")["restHash"]
    fringe = read(d / "qa/fringe.json")
    require(
        face_hash and face_hash == fringe["restHash"],
        "Resample the head before fitting hair.",
    )
    if not quick:
        layers = {"Fringe_" + lock["layer"] for lock in fringe["locks"]}
        checks = [item.split("@") for item in s["surfaceTest"]["pairs"]]
        for layer in sorted(layers):
            require(
                any(
                    re.fullmatch(a, layer) and re.fullmatch(b, "Body")
                    for x, y in checks
                    for a, b in ((x, y), (y, x))
                ),
                "Missing surfaceTest pair: " + layer + "@Body",
            )
    if quick:
        print("Draft only. No QA.")
        return
    exec_in(d, [py, "-X", "utf8", DIR / "check_blend.py"], "external.log")
    exec_in(d, ["node", DIR / "check.mjs"])
    t = s["surfaceTest"]
    exec_in(
        d,
        [
            sys.executable,
            "-X",
            "utf8",
            DIR / "contacts.py",
            folder,
            "--strict",
            "--steps",
            t["steps"],
            "--pairs",
            *t["pairs"],
        ],
    )
    pairs = read(d / "qa/contacts.json")["pairs"]
    require(
        any("Body" not in pair or not set(pair).intersection(layers) for pair in pairs),
        "Add checks for clothing, accessories or back hair alongside the fringe.",
    )
    exec_in(d, [sys.executable, "-X", "utf8", DIR / "review.py", folder])
    digest = sha(folder / (s["name"] + "_全身.glb"))
    require(
        all(
            read(d / "qa" / f)["sha256"] == digest
            for f in ("contacts.json", "check.json")
        ),
        "Stale audit",
    )
    save(
        status,
        {
            "state": "automated-checks-passed",
            "sha256": digest,
            "visualReview": "required",
        },
    )
    print("Review screenshots and actual poses in", d / "qa")


def replay(out, name, source):
    init(out, name, name, source)
    build(out)
    gen = out / (name + "_全身.glb")
    control = source / "01_模型" / (name + "_全身.glb")
    d = out / "工程"
    exec_in(
        d,
        [
            kit.interpreter(),
            "-B",
            "-X",
            "utf8",
            DIR / "compare.py",
            gen,
            "--original",
            control,
            "--report",
            d / "qa/compare.json",
            "--strict",
        ],
    )
    result = {
        "matchesApprovedFace": read(d / "qa/compare.json")["matchesApprovedFace"],
        "identical": sha(gen) == sha(control),
        "built": sha(gen),
        "reference": sha(control),
    }
    save(d / "qa/replay.json", result)
    print("Face replay results", result)


def main():
    p = argparse.ArgumentParser(
        description="Build from an external model project and a new drawing."
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    for k in ("inspect", "preview", "replay", "init", "build", "align", "freeze"):
        a = sub.add_parser(k)
        if k != "inspect":
            a.add_argument("project", type=Path)
        if k in ("inspect", "replay", "preview", "init"):
            a.add_argument(
                "--base",
                required=True,
                type=Path,
                help="One original model ZIP or extracted reference project",
            )
            a.add_argument(
                "--style",
                choices=STYLES,
                help="Select a project when --base contains multiple folders",
            )
        if k == "build":
            a.add_argument("--draft", action="store_true")
        if k == "align":
            a.add_argument(
                "eyes",
                nargs="+",
                help="1,leftX,leftY,rightX,rightY (screen coordinates)",
            )
        if k == "init":
            a.add_argument("--name", required=True)
            a.add_argument(
                "--ref",
                required=True,
                type=Path,
                nargs="+",
                help="New character sheet(s)",
            )
        if k == "freeze":
            a.add_argument("output", type=Path)
    opt = p.parse_args()
    c = opt.cmd
    if c == "doctor":
        return kit.doctor(kit.interpreter())
    kit.verify()
    if c != "inspect":
        folder = opt.project.resolve()
        check_dir(folder)
    if hasattr(opt, "base"):
        with reference.project(opt.base, opt.style) as (style, source):
            if c == "inspect":
                print("Valid external project:", style)
                print(
                    "Available sheets and views:",
                    *[key for key in reference.ART if (source / key).is_file()],
                )
                return
            base = opt.base.resolve()
            require(
                folder != base and base not in folder.parents,
                "Use a separate output directory.",
            )
            if c == "replay":
                return replay(folder, style, source)
            if c == "preview":
                require(
                    not folder.exists() or not any(folder.iterdir()),
                    "Preview requires a new output directory.",
                )
                folder.mkdir(parents=True, exist_ok=True)
                file = folder / (style + " · 全身预览.html")
                shutil.copyfile(source / "互动预览.html", file)
                print("Original reference preview only:", file)
                return
            return init(folder, style, opt.name, source, opt.ref)
    if c == "build":
        build(folder, opt.draft)
    elif c == "align":
        exec_in(folder / "工程", ["node", DIR / "align.mjs", *opt.eyes])
    elif c == "freeze":
        cfg = read(folder / "design.json")
        lint(folder, cfg)
        out = opt.output.resolve()
        check_dir(out)
        require(
            not out.exists() and folder not in out.parents,
            "Choose a new output directory.",
        )
        out.mkdir(parents=True)
        shutil.copyfile(folder / "design.json", out / "design.json")
        shutil.copytree(folder / "refs", out / "refs")
        shutil.copytree(
            folder / "工程",
            out / "工程",
            ignore=shutil.ignore_patterns(
                "qa", "art", "textures", "*.log", "*.blend1", "*.blend2", "__pycache__"
            ),
        )
        for d in ("art", "qa"):
            (out / "工程" / d).mkdir()
        for key in ("portraitMap", "templeMap"):
            if not cfg["identity"]["face"].get(key):
                continue
            rel = cfg["identity"]["face"][key]
            src = (folder / rel).resolve()
            require(folder in src.parents and src.is_file(), "Missing project map")
            if not (out / rel).is_file():
                (out / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, out / rel)
        print("Editable sources only. Run build on", out)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Remove -O to keep all checks enabled.")
    main()
