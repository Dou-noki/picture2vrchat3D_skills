"""Build local dependencies from pinned versions. Keep dependencies outside the skill."""

import os
import shutil
import subprocess
import sys
from kit import verify, RUNTIME, PY, DIR, doctor
import argparse


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--chromium",
        action="store_true",
        help="Download Playwright Chromium if no installed Chrome/Edge",
    )
    p.add_argument(
        "--offline", action="store_true", help="Use existing uv and npm caches"
    )
    a = p.parse_args()
    if a.offline and a.chromium:
        p.error("Choose --offline or --chromium")
    verify()
    if not shutil.which("node") or not shutil.which("npm"):
        p.error("Install Node.js 24 with npm.")
    node = int(
        subprocess.check_output(["node", "-p", 'process.versions.node.split(".")[0]'])
    )
    if node < 22:
        p.error("Install Node.js 24 before proceeding.")
    RUNTIME.mkdir(parents=True, exist_ok=True)

    def run(*cmd):
        print(">", *cmd, flush=True)
        subprocess.run(list(map(str, cmd)), check=True, cwd=RUNTIME)

    cache = ["--offline"] if a.offline else []
    if shutil.which("uv"):
        if not PY.is_file():
            run("uv", "venv", "--python", "3.11", *cache, "venv")
        run(
            "uv",
            "pip",
            "install",
            *cache,
            "--python",
            PY,
            "-r",
            DIR / "deps/requirements.txt",
        )
    else:
        if a.offline:
            p.error("Offline mode needs uv, cached Python packages and npm cache.")
        if not PY.is_file():
            if sys.version_info[:2] == (3, 11):
                run(sys.executable, "-m", "venv", "venv")
            elif os.name == "nt" and shutil.which("py"):
                run("py", "-3.11", "-m", "venv", "venv")
            elif shutil.which("python3.11"):
                run("python3.11", "-m", "venv", "venv")
            else:
                p.error("Install Python 3.11 x64 or uv first.")
        run(
            PY,
            "-m",
            "pip",
            "install",
            "--only-binary=:all:",
            "-r",
            DIR / "deps/requirements.txt",
        )
    for file in ("package.json", "package-lock.json"):
        shutil.copy2(DIR / "deps" / file, RUNTIME / file)
    run(
        shutil.which("npm.cmd" if os.name == "nt" else "npm"),
        "ci",
        "--no-fund",
        "--no-audit",
        *cache,
    )
    if a.chromium:
        run("node", "node_modules/playwright/cli.js", "install", "chromium")
    doctor(str(PY))


if __name__ == "__main__":
    main()
