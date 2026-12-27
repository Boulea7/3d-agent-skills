"""Build local distribution files from the same Git commit, without a network."""

import base64
import hashlib
import os
import subprocess
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "3d-agent-skills/"


def git(*args):
    return subprocess.check_output(
        ["git", *args], cwd=ROOT, env={**os.environ, "TZ": "UTC"}
    )


def main():
    commit = git("rev-parse", "--verify", "HEAD").decode().strip()
    dest = ROOT / "dist" / commit[:12]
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
        radio = PREFIX + "examples/radio/"
        page = tree.read(radio + "index.html")
        for view in ("00", "01", "10", "11", "rear"):
            name = view + ".png"
            token = f'"{name}"'.encode()
            if page.count(token) != 1:
                raise SystemExit(f"Expected one reference to {name}")
            data = base64.b64encode(tree.read(radio + name))
            page = page.replace(token, b'"data:image/png;base64,' + data + b'"')
    emit("harbor-radio.html", page)
    emit("SHA256SUMS", "".join(files).encode())


if __name__ == "__main__":
    main()
