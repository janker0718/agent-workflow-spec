"""Check the public allowlist or write two local ZIPs. Never uploads."""
import argparse
import json
import posixpath
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import adapt
from check import VERSION

SOURCE = (*adapt.PUBLIC, ".gitignore", ".gitattributes", ".github/workflows/check.yml",
          ".github/ISSUE_TEMPLATE/bug_report.md", ".github/ISSUE_TEMPLATE/proposal.md",
          ".github/PULL_REQUEST_TEMPLATE.md", "SECURITY.md", "CODE_OF_CONDUCT.md", "SPEC.en.md",
          "README.md", "README.en.md", "CHANGELOG.md", "ADOPTION.md", "BENCHMARK.md",
          "CONTRIBUTING.md", "PROPOSAL.md", "LIFECYCLE.md",
          "adapt.py", "aw.py", "bench.py", "check.py", "policy.py", "release.py",
          "examples/team.json", "examples/layers.json", "examples/task.json",
          "tests/cases.json", "tests/behavior.json", "tests/test_adapt.py", "tests/test_bench.py",
          "tests/test_lifecycle.py", "tests/test_policy.py", "tests/test_release.py")

# Deliberately limited, generic signals. Do not print matched content.
PRIVATE = re.compile(
    r"(?i)(?:\b[a-z]:[\\/]|/(?:home|Users)/[\w.-]+/|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\b(?:sk-|ghp_|github_pat_|AKIA)[\w-]{16,}|Bearer\s+[\w.-]{12,}"
    r"|(?:password|api[_-]?key|access[_-]?token|client_secret)[\"']?\s*[:=]\s*[\"']?[^\s\"']{6,}"
    r"|https?://(?:[^/\s@]+@|localhost\b|127\.|10\.|192\.168\.|172\.(?:1[6-9]|2\d|3[01])\.|[\w.-]+\.(?:internal|local|corp)\b))")


def check_content(files):
    for name, data in files.items():
        text = data.decode("utf-8")
        if PRIVATE.search(text):
            raise ValueError(f"Review private content in {name}")
        if name.endswith(".md"):
            for link in re.findall(r"\]\(([^)]+)\)", text):
                if link.startswith(("https://", "http://", "#")):
                    continue
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), link.split("#")[0]))
                if target not in files and not any(p.startswith(target + "/") for p in files):
                    raise ValueError(f"Missing local link in {name}")


def validate(files):
    check_content(files)
    versions = [files["SPEC.md"].decode().splitlines()[0].split()[-1],
                json.loads(files["examples/team.json"])["version"],
                json.loads(files["examples/layers.json"])["base"]["version"]]
    for name in ("README.md", "README.en.md", "SPEC.en.md", "CHANGELOG.md", "check.py"):
        match = re.search(rb"\d+\.\d+\.\d+", files[name])
        if not match:
            raise ValueError(f"Missing version in {name}")
        versions.append(match[0].decode())
    if set(versions) != {VERSION}:
        raise ValueError("Inconsistent release versions")


def packages():
    files = {name: adapt.public_bytes(name).replace(b"\r\n", b"\n") for name in SOURCE}
    validate(files)
    kit = {name: files[name] for name in adapt.PUBLIC}
    kit["CLAUDE.md"] = kit["AGENTS.md"]
    check_content(kit)
    return {f"agent-workflow-spec-{VERSION}.zip":
            {"agent-workflow-spec/" + name: data for name, data in files.items()},
            f"agent-workflow-spec-kit-{VERSION}.zip": kit}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--out", type=Path, help="new output directory")
    args = parser.parse_args()
    try:
        bundles = packages()
        if args.out:
            args.out.mkdir()
        for name, files in bundles.items():
            print(name, len(files), *sorted(files), sep="\n  ")
            if args.out:
                with ZipFile(args.out / name, "x") as archive:
                    for path, data in sorted(files.items()):
                        archive.writestr(ZipInfo(path), data)
    except (TypeError, IndexError, KeyError):
        parser.error("Invalid metadata in public files")
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
