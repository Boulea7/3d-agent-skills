"""Package committed sources and optional local Blender scenes offline."""

import argparse
import base64
import hashlib
import os
import subprocess
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "3d-agent-skills/"


def git(*args):
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, env={**os.environ, "TZ": "UTC"}
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--scenes", type=Path, help="directory prepared by release/scenes.py"
    )
    args = parser.parse_args()
    commit = git("rev-parse", "--verify", "HEAD").decode().strip()
    dest = ROOT / "dist" / commit[:12]
    if args.scenes:
        dest /= "with-scenes"
    dest.mkdir(parents=True, exist_ok=True)
    files = []

    def emit(name, content):
        target = dest / name
        if target.exists() and target.read_bytes() != content:
            raise SystemExit(f"Existing file differs: {target}")
        if not target.exists():
            target.write_bytes(content)
        files.append(f"{hashlib.sha256(content).hexdigest()}  {name}\n")
        print(target)
        return target

    def archive(*paths):
        return git("archive", "--format=zip", f"--prefix={PREFIX}", commit, *paths)

    source = emit("3d-agent-skills-source.zip", archive())
    emit(
        "3d-agent-skills-lite.zip",
        archive("LICENSE", "install.py", "docs/install.md", "skills"),
    )

    with ZipFile(source) as tree:

        def gallery(folder, suffix, views, output):
            base = PREFIX + "examples/" + folder + "/"
            page = tree.read(base + "index.html")
            for view in views:
                name = f"{view}.{suffix}"
                token = f'"{name}"'.encode()
                if page.count(token) != 1:
                    raise SystemExit(f"Expected one reference to {name}")
                data = base64.b64encode(tree.read(base + name))
                page = page.replace(
                    token, f'"data:image/{suffix};base64,'.encode() + data + b'"'
                )
            emit(output, page)

        gallery("radio", "png", ("00", "01", "10", "11", "rear"), "harbor-radio.html")
        signals = [f"{view}-{n}" for view in ("near", "far") for n in (16, 32, 64, 192)]
        signals.extend(("lit", "smooth", "matte", "no-strip"))
        gallery("signal", "webp", signals, "signal-station.html")
        if args.scenes:
            data = BytesIO()
            with ZipFile(data, "w") as scenes:
                for stem in ("near-64", "far-32", "harbor"):
                    name = stem + ".blend"
                    scenes.writestr(ZipInfo(name), (args.scenes / name).read_bytes())
                scenes.writestr(ZipInfo("LICENSE"), tree.read(PREFIX + "LICENSE"))
            emit("blender-scenes.zip", data.getvalue())
    emit("SHA256SUMS", "".join(files).encode())


if __name__ == "__main__":
    main()
