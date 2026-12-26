import tempfile
from unittest.mock import patch
import unittest
from pathlib import Path

import adapt


class AdapterTests(unittest.TestCase):
    def test_each_public_kit(self):
        with tempfile.TemporaryDirectory() as tmp:
            for client in ("codex", "agy", "cursor", "claude", "all"):
                with self.subTest(client=client):
                    target = Path(tmp) / client
                    adapt.export(client, target)
                    actual = {p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()}
                    expected = {"LICENSE", "SPEC.md", "LAYERS.md", *(f"rules/{name}.md" for name in
                                ("design", "java", "frontend", "review", "workflow", "environments"))}
                    if client != "claude":
                        expected.add("AGENTS.md")
                    if client in ("claude", "all"):
                        expected.add("CLAUDE.md")
                    self.assertEqual(actual, expected)
                    for name in expected:
                        src = "AGENTS.md" if name == "CLAUDE.md" else name
                        self.assertEqual((target / name).read_bytes(), (adapt.ROOT / src).read_bytes())

    def test_private_files_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "source"
            for name in adapt.PUBLIC:
                path = source / name
                path.parent.mkdir(exist_ok=True, parents=True)
                path.write_bytes(adapt.public_bytes(name))
            for name in ("team.local.json", ".env", "rules/internal.md"):
                (source / name).write_bytes(b"private-test-marker")
            target = Path(tmp) / "export"
            with patch.object(adapt, "ROOT", source.resolve()):
                adapt.export("all", target)
            for path in target.rglob("*"):
                if path.is_file():
                    self.assertNotIn(b"private-test-marker", path.read_bytes())

    def test_existing_destination_untouched(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            original = target / "AGENTS.md"
            original.write_text("mine", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                adapt.export("all", target)
            self.assertEqual(original.read_text(encoding="utf-8"), "mine")
            self.assertEqual(list(target.iterdir()), [original])


if __name__ == "__main__":
    unittest.main()
