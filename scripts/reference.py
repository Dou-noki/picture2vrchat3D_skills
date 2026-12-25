"""Read exactly one external, versioned reference. Never extract a whole archive."""

from contextlib import contextmanager
from pathlib import Path, PurePosixPath
import shutil
import tempfile
import zipfile

import kit

CATALOG = kit.read(kit.DIR / "sources.json")
ART = (
    "03_设计图/01_立绘.png",
    "03_设计图/02_四视与表情.png",
    "04_预览图/三视与表情.png",
)
MAX_FILE = 128 * 1024 * 1024


def locate(entries, style):
    matches = []
    for role in CATALOG:
        if style and role != style:
            continue
        lead = f"01_模型/{role}_全身.blend"
        for item in entries:
            if item == lead or item.endswith("/" + lead):
                matches.append((role, item[: -len(lead)]))
    if len(matches) != 1:
        raise SystemExit(
            "请指定一个完整的 Claude、GPT 或 Gemini 模型工程或 ZIP。"
            "找到多个时请指向单个目录或用 --style 指定。"
        )
    return matches[0]


def zip_names(archive):
    entries = {}
    for obj in archive.infolist():
        if obj.is_dir():
            continue
        name = obj.filename.replace("\\", "/")
        if "─" in name or (not obj.flag_bits & 0x800 and not name.isascii()):
            # Some archivers use CP936 for filenames, without setting the UTF-8 flag.
            try:
                data = name.encode("cp437")
                try:
                    name = data.decode("utf-8")
                except UnicodeDecodeError:
                    name = data.decode("gbk")
            except UnicodeError:
                pass  # Newer Python may have already decoded the Unicode path field.
        parts = PurePosixPath(name).parts
        if (
            not parts
            or name.startswith("/")
            or ".." in parts
            or ":" in name
            or "__MACOSX" in parts
        ):
            continue
        if name in entries:
            raise SystemExit("ZIP 内有重复文件名，请先检查并解压。")
        entries[name] = obj
    return entries


def validate(folder, role):
    # Blender topology indices and the offline capture API are tied to these releases.
    for item, expected in CATALOG[role].items():
        f = folder / item
        if not f.is_file() or not f.resolve().is_relative_to(folder):
            raise SystemExit(f"参考工程缺少 {item}，请完整解压对应角色文件。")
        if kit.sha(f) != expected:
            raise SystemExit(
                f"{item} 与 {role} 发布版不符。请使用同一份原工程初始化，"
                "在输出副本中编辑。"
            )
    for item in ART:
        if (folder / item).exists() and not (folder / item).resolve().is_relative_to(
            folder
        ):
            raise SystemExit("外链文件不属于参考工程。")


@contextmanager
def project(source, style=None):
    source = source.expanduser().resolve()
    if source.is_dir():
        options = [source]
        if not (source / "01_模型").is_dir():
            options = [f for f in source.iterdir() if f.is_dir() and not f.is_symlink()]
        names = [
            f.relative_to(source).as_posix()
            for p in options
            for f in (p / "01_模型").glob("*_全身.blend")
        ]
        role, prefix = locate(names, style)
        folder = (source / prefix).resolve()
        validate(folder, role)
        yield role, folder
        return
    if not source.is_file() or not zipfile.is_zipfile(source):
        raise SystemExit(
            "需要至少一份外部参考模型工程，单独的图像、GLB 或网页无法替代。"
        )
    with tempfile.TemporaryDirectory(prefix="p2v-ref-") as temp:
        folder = Path(temp).resolve()
        with zipfile.ZipFile(source) as archive:
            entries = zip_names(archive)
            role, prefix = locate(entries, style)
            # All output names come from the fixed catalog, never from ZipInfo.filename.
            for rel in (*CATALOG[role], *ART):
                member = entries.get(prefix + rel)
                if not member:
                    continue
                if member.file_size > MAX_FILE:
                    raise SystemExit("参考工程文件超出预期大小。")
                dest = folder / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as src, dest.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
        validate(folder, role)
        yield role, folder


def install_web(destination):
    """Use the exact three.js modules in the pinned npm installation at project creation."""
    root = kit.RUNTIME / "node_modules" / "three"
    assets = [
        "LICENSE",
        "build/three.core.min.js",
        "build/three.module.min.js",
        "examples/jsm/utils/BufferGeometryUtils.js",
        "examples/jsm/loaders/GLTFLoader.js",
        "examples/jsm/controls/OrbitControls.js",
    ]
    if (
        not (root / "package.json").exists()
        or kit.read(root / "package.json")["version"] != "0.180.0"
    ):
        raise SystemExit("请先运行 python scripts/setup.py 安装网页渲染依赖。")
    destination.mkdir()
    for item in assets:
        shutil.copyfile(root / item, destination / Path(item).name)
