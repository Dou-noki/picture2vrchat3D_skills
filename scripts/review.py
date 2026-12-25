"""Pair a locally captured reference with this specific build."""

from pathlib import Path
import sys
import json
from kit import read

HERE = Path(__file__).parent


def report(folder):
    cfg = read(folder / "design.json")
    work = folder / "工程"
    head = read(work / "native.json")
    out = work / "qa"
    before = "../reference/"
    after = "match-"
    native = "../native"
    art = "../../" + cfg["references"][-1]["path"]
    model = "../../" + cfg["name"] + "_全身.glb"
    for i in ("eyes", "front", "tilt", "shy", "wink", "welcome", "closed", "profile"):
        for stem in (before, after):
            if not (out / (stem + i + ".jpg")).is_file():
                raise ValueError("Missing portrait " + stem + i)
    data = [
        dict(
            case=cfg["style"],
            name=cfg["name"],
            study=cfg["identity"]["study"],
            before=before,
            after=after,
            native=native,
            art=art,
            model=model,
            vertices=head["vertices"],
            keys=len(head["keys"]) - 1,
            meshes=len(head["objects"]) - 1,
            images=len(head["images"]),
            atlas=head["images"]["Portrait.png"]["size"][0],
        )
    ]
    html = (HERE / "portrait.html").read_text("utf8")
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    (out / "portrait-review.html").write_text(
        html.replace("/*ENTRIES*/[]", payload), "utf8"
    )


if __name__ == "__main__":
    report(Path(sys.argv[1]).resolve())
