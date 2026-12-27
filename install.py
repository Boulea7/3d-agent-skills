#!/usr/bin/env python3
"""Install the two plain Markdown skills without contacting any service."""

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "skills"
NAMES = ("brief-3d", "build-3d")
# User and project roots respectively. Shared project roots are installed once.
CLIENTS = {
    "codex": (".agents", ".agents"),
    "claude": (".claude", ".claude"),
    "antigravity": (".gemini/config", ".agents"),
    "copilot": (".copilot", ".github"),
}


def roots(clients, project):
    home = Path.home() if project is None else project.expanduser().resolve(strict=True)
    if not home.is_dir():
        raise ValueError(f"Not a directory: {home}")
    for client in CLIENTS if "all" in clients else clients:
        personal, local = CLIENTS[client]
        yield home / (local if project is not None else personal) / "skills"


def contents(directory):
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Expected a real directory: {directory}")
    files = {}
    for path in sorted(directory.rglob("*")):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError(f"Check this link or special file manually: {path}")
        if path.is_file():
            files[path.relative_to(directory)] = path.read_bytes()
    return files


def inspect(src, dest, args):
    expected = contents(src)
    if not expected.get(Path("SKILL.md")) or any(p.suffix != ".md" for p in expected):
        raise ValueError(f"Expected a Markdown skill: {src}")
    if not os.path.lexists(dest):
        return "MISSING" if args.check else "INSTALL"
    if contents(dest) == expected:
        return "OK"
    if args.upgrade and (dest / "SKILL.md").is_file():
        return "BACKUP+UPDATE"
    return "DIFFERENT"


def install(src, dest, action):
    folder = dest.parent
    folder.mkdir(parents=True, exist_ok=True)
    # Stage next to the destination so the rename stays on one filesystem.
    with tempfile.TemporaryDirectory(dir=folder.parent, prefix=".3d-stage-") as tmp:
        stage = Path(tmp) / dest.name
        shutil.copytree(src, stage)
        if contents(stage) != contents(src):
            raise ValueError(f"Staged copy differs: {dest}")
        backup = None
        if action == "BACKUP+UPDATE":
            backup = (
                Path(tempfile.mkdtemp(dir=folder.parent, prefix="3d-backup-"))
                / dest.name
            )
            dest.rename(backup)
            print(f"Previous version saved at {backup}")
        try:
            if os.path.lexists(dest):
                raise FileExistsError(dest)
            stage.rename(dest)
        except OSError:
            if backup is not None and not os.path.lexists(dest):
                backup.rename(dest)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clients", choices=[*CLIENTS, "all"], nargs="+")
    parser.add_argument(
        "--project", type=Path, help="existing project root (default: user install)"
    )
    parser.add_argument(
        "--skill", choices=NAMES, action="append", help="select one or repeat"
    )
    parser.add_argument(
        "--dry-run", action="store_true", help="show plan without writing"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check", action="store_true", help="compare installed files without writing"
    )
    mode.add_argument(
        "--upgrade",
        action="store_true",
        help="back up differing skills before replacing",
    )
    args = parser.parse_args()
    # Check every target before writing anything, including shared project roots.
    plan = []
    for root in dict.fromkeys(roots(args.clients, args.project)):
        for name in dict.fromkeys(args.skill or NAMES):
            src, dest = SOURCE / name, root / name
            action = inspect(src, dest, args)
            plan.append((src, dest, action))
            print(action, dest)
    if any(a in ("MISSING", "DIFFERENT") for _, _, a in plan):
        print(
            "No changes made. Inspect differing files before using --upgrade.",
            file=sys.stderr,
        )
        return 1
    if not args.dry_run and not args.check:
        for src, dest, action in plan:
            if action != "OK":
                install(src, dest, action)
                if contents(src) != contents(dest):
                    raise ValueError(f"Installed copy differs: {dest}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
