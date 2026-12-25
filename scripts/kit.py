"""External model inputs. Keep tool dependencies out of the skill."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent if DIR.name == "scripts" else DIR
ASSETS = ROOT / "assets"
RUNTIME = (
    Path(
        os.environ.get(
            "ART_RUNTIME", str(Path.home() / ".cache" / "picture2vrchat3d" / "v3")
        )
    )
    .expanduser()
    .resolve()
)
PY = RUNTIME / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
DEPS = {
    "three": "STUDIO_THREE",
    "sharp": "STUDIO_SHARP",
    "playwright": "STUDIO_PLAYWRIGHT",
    "gltf-validator": "GLTF_VALIDATOR",
}


def interpreter():
    return str(PY) if PY.exists() else os.getenv("BPY") or sys.executable


def sha(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def read(p):
    return json.loads(p.read_text("utf-8-sig"))


def verify():
    if RUNTIME == ROOT or ROOT in RUNTIME.parents:
        raise SystemExit("Set ART_RUNTIME to a separate directory outside the skill.")
    for p in [
        ASSETS / "common" / "model.py",
        DIR / "import_reference.py",
        DIR / "check.mjs",
        DIR / "contacts.py",
        DIR / "deps" / "package.json",
    ]:
        if not p.is_file():
            raise SystemExit("Missing tool: " + str(p))
    print("Tool files present. Model projects are supplied separately.", flush=True)


def env():
    e = {
        **os.environ,
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUTF8": "1",
        "PROBE": "",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONNOUSERSITE": "1",
    }
    e.pop("PYTHONOPTIMIZE", None)
    for pkg, key in DEPS.items():
        module = RUNTIME / "node_modules" / pkg
        if (module / "package.json").is_file():
            e[key] = str(module)
    if not e.get("ART_CHANNEL"):
        if os.name == "nt":
            roots = [
                Path(os.environ.get(k, "."))
                for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")
            ]
            for channel, file in [
                ("chrome", "Google/Chrome/Application/chrome.exe"),
                ("msedge", "Microsoft/Edge/Application/msedge.exe"),
            ]:
                if any((r / file).exists() for r in roots):
                    e["ART_CHANNEL"] = channel
                    break
            else:
                e["ART_CHANNEL"] = "chromium"
        elif sys.platform == "linux" and not shutil.which("google-chrome"):
            e["ART_CHANNEL"] = "chromium"
    return e


def doctor(python, assets_only=False):
    verify()
    if assets_only:
        return
    e = env()
    if not shutil.which("node"):
        raise SystemExit("Node.js missing. Install Node.js 24 with npm.")
    try:
        subprocess.run(
            [
                python,
                "-X",
                "utf8",
                "-c",
                """import sys,numpy,scipy,importlib.metadata as m
import bpy
print(sys.version.split()[0],bpy.app.version_string,numpy.__version__,scipy.__version__,flush=True)
assert sys.version_info[:2]==(3,11) and [m.version(k) for k in ('bpy','numpy','scipy')]==['4.5.18','1.26.4','1.17.1']""",
            ],
            check=True,
            env=e,
            cwd=DIR,
        )
        subprocess.run(
            [
                "node",
                "-e",
                """(async()=>{
const mods={three:'STUDIO_THREE',sharp:'STUDIO_SHARP',playwright:'STUDIO_PLAYWRIGHT','gltf-validator':'GLTF_VALIDATOR'}
const m=require('./deps/package.json').dependencies
console.log('node',process.version)
for(let [k,v] of Object.entries(mods)){
 let mod=process.env[v]||k, value=require(mod+'/package.json').version
 console.log(k,value)
 if(!require(mod)||value!==m[k])throw Error('Expected '+m[k])
}
const channel=process.env.ART_CHANNEL||'chrome'
const b=await require(process.env.STUDIO_PLAYWRIGHT||'playwright').chromium.launch({channel:channel==='chromium'?undefined:channel,args:['--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']})
try{
 const page=await b.newPage({offline:true})
 const ok=await page.evaluate(()=>!!document.createElement('canvas').getContext('webgl2'))
 if(!ok)throw Error('WebGL 2 required for validation')
 console.log(channel,b.version(),'WebGL 2 OK')
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})""",
            ],
            cwd=DIR,
            env=e,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        raise SystemExit(
            "Check Python 3.11, Node 24 and Chrome or Edge. Run python scripts/setup.py (add --chromium if needed)."
        )
