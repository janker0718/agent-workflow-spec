"""Agent Workflow Spec: explicit project-local lifecycle commands."""
import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path

import adapt
from check import VERSION
from policy import unique

DIR = ".agent-workflow"
META = DIR + "/manifest.json"
START = b"<!-- agent-workflow:start -->"
END = b"<!-- agent-workflow:end -->"
NAMES = tuple(DIR + "/" + n for n in adapt.PUBLIC if n != "AGENTS.md")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def lf(data):
    return data.replace(b"\r\n", b"\n")


def digest(data):
    return hashlib.sha256(lf(data)).hexdigest()


def version_number(text):
    require(isinstance(text, str) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", text), "Invalid version")
    return tuple(map(int, text.split(".")))


def root_path(path):
    path = Path(os.path.abspath(path))
    require(path.is_dir() and path.resolve() == path, "Use an existing, non-linked project directory")
    home = Path.home().resolve()
    protected = [home / x for x in (".codex", ".gemini", ".claude", ".cursor", ".agents")]
    if os.getenv("CODEX_HOME"):
        protected.append(Path(os.environ["CODEX_HOME"]).resolve())
    require(path != home and path.parent != path and path != adapt.ROOT and
            not any(path.is_relative_to(p) for p in protected), "Refusing home, global or source directory")
    return path


def read(path):
    if not os.path.lexists(path):
        return None
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and path.resolve() == path,
            f"Not an ordinary file: {path.name}")
    return path.read_bytes()


def block():
    text = adapt.public_bytes("AGENTS.md").decode("utf-8")
    text = re.sub(r"(?<![\w/])(rules/|SPEC\.md|LAYERS\.md)", DIR + r"/\1", text)
    return b"\n\n" + START + b"\n" + text.rstrip().encode() + b"\n" + END + b"\n"


def matches(data, expected):
    # Older manifests hashed raw checkout bytes.
    if digest(data) == expected or hashlib.sha256(data).hexdigest() == expected:
        return True
    crlf = lf(data).replace(b"\n", b"\r\n")
    return hashlib.sha256(crlf).hexdigest() == expected


def parse_entry(content, expected, name):
    require(content is not None and content.count(START) == content.count(END) == 1,
            f"Missing or duplicate block: {name}")
    start = content.index(START)
    require(start < content.index(END), f"Invalid markers: {name}")
    prefix = re.search(rb"(?:\r?\n){2}\Z", content[:start])
    require(prefix is not None, f"Edited block: {name}")
    left = prefix.start()
    right = content.index(END) + len(END) + 1
    if content[right-1:right+1] == b"\r\n":
        right += 1
    # v0.4/0.5 wrapped a CRLF template in LF markers on Windows.
    body = lf(content[start + len(START):content.index(END)])[1:-1]
    legacy = b"\n\n" + START + b"\n" + body.replace(b"\n", b"\r\n") + b"\n" + END + b"\n"
    require(content[right-1:right] == b"\n" and
            (matches(content[left:right], expected) or
             (lf(legacy) == lf(content[left:right]) and hashlib.sha256(legacy).hexdigest() == expected)),
            f"Edited block: {name}")
    return content[:left], content[right:]


def plan(root, action, client=None):
    for folder in (root / DIR, root / DIR / "rules"):
        if os.path.lexists(folder):
            require(folder.is_dir() and folder.resolve() == folder, "Unsafe managed directory")
    before = {n: read(root / n) for n in (*NAMES, META)}
    if action == "install":
        require(client in adapt.CLIENTS, "Unknown client")
        for n, data in before.items():
            require(data is None, f"Occupied: {n}. Check existing installation or move conflicting files.")
        before.update({n: read(root / n) for n in adapt.CLIENTS[client]})
        entries = {n: before[n] is not None for n in adapt.CLIENTS[client]}
        meta = {"client": client, "entries": entries}
    else:
        require(before[META] is not None, "Not installed or missing manifest")
        meta = json.loads(before[META].decode("utf-8"), object_pairs_hook=unique)
        require(isinstance(meta, dict) and set(meta) == {"version", "client", "entries", "hashes", "block"},
                "Invalid manifest")
        client, entries = meta["client"], meta["entries"]
        require(isinstance(client, str) and client in adapt.CLIENTS and isinstance(entries, dict)
                and set(entries) == set(adapt.CLIENTS[client])
                and all(type(v) is bool for v in entries.values()), "Invalid managed entries")
        require(isinstance(meta["hashes"], dict) and set(meta["hashes"]) == set(NAMES), "Invalid file list")
        for n in NAMES:
            require(before[n] is not None and matches(before[n], meta["hashes"][n]),
                    f"Missing or modified: {n}")
        installed = version_number(meta["version"])
        require(before[DIR + "/SPEC.md"].partition(b"\n")[0].rstrip(b"\r") == f"# Agent Workflow Spec {meta['version']}".encode(),
                "Version mismatch")
        if action == "update":
            require(installed <= version_number(VERSION), "Refusing downgrade")
        before.update({name: read(root / name) for name in entries})
    after = before.copy()
    for name in entries:
        current = before[name] or b""
        if action == "install":
            require(START not in current and END not in current, f"Untracked block: {name}")
        current.decode("utf-8")
        if action == "install":
            left, right = current, b""
        else:
            left, right = parse_entry(current, meta["block"], name)
        if action == "uninstall":
            after[name] = left + right if left or right or entries[name] else None
        elif action != "doctor":
            newline = b"\r\n" if b"\r\n" in current else b"\n"
            updated = left + lf(block()).replace(b"\n", newline) + right
            after[name] = current if lf(updated) == lf(current) else updated
    if action == "doctor":
        if installed == version_number(VERSION):
            require(matches(block(), meta["block"]) and all(
                lf(before[n]) == lf(adapt.public_bytes(n[len(DIR) + 1:])) for n in NAMES
            ), "Same-version package mismatch")
        print(f"OK {client} {meta['version']} | {len(NAMES)} files | latest bundled: {VERSION}")
        print("Managed files checked. Confirm rule loading in a fresh client session.")
        if "AGENTS.md" in entries and os.path.lexists(root / "AGENTS.override.md"):
            print("Warning: AGENTS.override.md may shadow AGENTS.md")
    elif action == "uninstall":
        for name in (*NAMES, META):
            after[name] = None
    else:
        for name in NAMES:
            source = adapt.public_bytes(name[len(DIR) + 1:])
            if before[name] is None or lf(before[name]) != lf(source):
                after[name] = source
        meta.update(version=VERSION, block=digest(block()), hashes={n: digest(after[n]) for n in NAMES})
        after[META] = (json.dumps(meta, indent=2, sort_keys=True) + "\n").encode()
    return [(root / n, before[n], data) for n, data in after.items() if data != before[n]]


def replace(path, data):
    if data is None:
        path.unlink()
        return
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        temp.write_bytes(data)
        if path.exists():
            temp.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def prune(root):
    for p in (root / DIR / "rules", root / DIR):
        try:
            p.rmdir()  # Never remove unknown files.
        except OSError:
            pass


def run(root, action, client=None, dry_run=False):
    root = root_path(root)
    changes = plan(root, action, client)
    if dry_run:
        for path, old, new in changes:
            print("remove" if new is None else "create" if old is None else "update", path.relative_to(root))
        return len(changes)
    done, created = [], []
    try:
        if action == "install":
            for folder in (root / DIR, root / DIR / "rules"):
                if not folder.exists():
                    folder.mkdir()
                    created.append(folder)
        for path, old, new in changes:
            require(read(path) == old, f"Concurrent change: {path.name}")
            replace(path, new)
            done.append((path, old, new))
    except Exception:
        for path, old, new in reversed(done):
            if read(path) == new:
                replace(path, old)
        for folder in reversed(created):
            if not any(folder.iterdir()):
                folder.rmdir()
        raise
    if action == "uninstall":
        prune(root)
    return len(changes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    commands = parser.add_subparsers(dest="action", required=True)
    for name in ("install", "update", "doctor", "uninstall"):
        cmd = commands.add_parser(name)
        cmd.add_argument("project", type=Path, help="existing project directory")
        if name == "install":
            cmd.add_argument("--client", choices=adapt.CLIENTS, default="all")
        if name != "doctor":
            cmd.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        count = run(args.project, args.action, getattr(args, "client", None), getattr(args, "dry_run", False))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    if args.action != "doctor":
        print(f"{args.action}: {count} files" + (" (preview)" if args.dry_run else ""))


if __name__ == "__main__":
    main()
