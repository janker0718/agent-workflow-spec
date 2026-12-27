import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import adapt
import release


class Packaging(unittest.TestCase):
    def test_public_content(self):
        source, kit = release.packages().values()
        self.assertEqual(set(kit), {*adapt.PUBLIC, "CLAUDE.md"})
        self.assertEqual(kit["CLAUDE.md"], kit["AGENTS.md"])
        self.assertFalse(any("runs/" in p or ".local." in p for p in source))

    def test_kit_explains_private_paths_and_separate_previews(self):
        source, kit = release.packages().values()
        self.assertNotIn(".gitignore", kit)
        self.assertIn("git check-ignore", kit["LAYERS.md"].decode())
        for name in ("README.md", "README.en.md"):
            text = source["agent-workflow-spec/" + name].decode()
            self.assertIn(".gitignore", text)
            self.assertIn("my-project/", text)
            previews = [part for part in text.split("```sh\n")[1:] if "--dry-run" in part.split("```")[0]]
            self.assertEqual(len(previews), 3)
            for part in previews:
                self.assertEqual(len(part.split("```")[0].strip().splitlines()), 1)

    def test_rules_identical_in_both_archives(self):
        source, kit = release.packages().values()
        for name in adapt.PUBLIC:
            self.assertEqual(source["agent-workflow-spec/" + name], kit[name])
        for name in adapt.RULES:
            self.assertIn(f"rules/{name}.md", kit["AGENTS.md"].decode())

    def test_unlisted_private_files_stay_out_of_both_packages(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp).resolve()
            for name in release.SOURCE:
                path = source / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(adapt.public_bytes(name))
            before = release.packages()
            for name in (".private/team.json", "rules/team.local.md", ".env", "auth.json"):
                path = source / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"private-marker")
            with patch.object(adapt, "ROOT", source):
                self.assertEqual(release.packages(), before)

    def test_private_content_and_broken_links(self):
        for sample in ("sk-" + "x"*30, "C:" + "/Users/sample", "api_key" + "=abcdefghi",
                       "https://" + "10.1.2.3", "[missing](unknown.md)"):
            with self.assertRaisesRegex(ValueError, "AGENTS.md"):
                release.validate({"AGENTS.md": sample.encode()})

    def test_mismatched_version(self):
        files = {n: adapt.public_bytes(n) for n in release.SOURCE}
        for name in ("SPEC.md", "SPEC.en.md"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "versions"):
                release.validate({**files, name: b"# Agent Workflow Spec 9.0.0"})

    def test_kit_cannot_reference_source_only_doc(self):
        files = {n: adapt.public_bytes(n) for n in adapt.PUBLIC}
        files["AGENTS.md"] += b"[source](README.md)"
        with self.assertRaisesRegex(ValueError, "Missing local link"):
            release.check_content(files)
