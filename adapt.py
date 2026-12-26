"""Export a standalone, project-local Markdown kit. No home-directory discovery."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLIENTS = {
    "codex": ("AGENTS.md",),
    "agy": ("AGENTS.md",),
    "cursor": ("AGENTS.md",),
    "claude": ("CLAUDE.md",),
    "all": ("AGENTS.md", "CLAUDE.md"),
}
RULES = ("design", "java", "frontend", "review", "workflow", "environments")
PUBLIC = ("AGENTS.md", "SPEC.md", "LAYERS.md", "LICENSE", *(f"rules/{name}.md" for name in RULES))


def public_bytes(name):
    path = ROOT / name
    if not path.is_file() or path.stat().st_nlink != 1 or path.is_symlink() or path.resolve() != path:
        raise ValueError(f"Expected regular public file: {name}")
    return path.read_bytes()


def export(client, destination):
    files = {name: public_bytes(name) for name in PUBLIC}
    entry = files.pop("AGENTS.md")
    for filename in CLIENTS[client]:
        files[filename] = entry
    # Atomic reservation prevents writes into any existing project or link.
    destination.mkdir()
    (destination / "rules").mkdir()
    for name, content in files.items():
        with (destination / name).open("xb") as output:
            output.write(content)
    return sorted(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=CLIENTS)
    parser.add_argument("output", type=Path, help="new directory under an existing parent")
    args = parser.parse_args()
    try:
        names = export(args.client, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"{args.client}: {len(names)} public files in {args.output}")


if __name__ == "__main__":
    main()
