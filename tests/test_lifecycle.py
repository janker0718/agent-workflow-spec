import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import aw


class Lifecycle(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.entry = self.root / "AGENTS.md"
        self.spec = self.root / aw.DIR / "SPEC.md"

    def snapshot(self):
        return {p.relative_to(self.root): p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

    def test_roundtrip_with_user_changes(self):
        self.entry.write_bytes(b"local\r\n")
        aw.run(self.root, "install", "all")
        self.assertIn(b".agent-workflow/rules/design.md", self.entry.read_bytes())
        with self.entry.open("ab") as f:
            f.write(b"user note")
        self.assertEqual(aw.run(self.root, "update"), 0)
        aw.run(self.root, "uninstall")
        self.assertEqual(self.snapshot(), {Path("AGENTS.md"): b"local\r\nuser note"})

    def test_doctor_reports_file_scope_without_writing(self):
        aw.run(self.root, "install", "codex")
        saved = self.snapshot()
        with patch("builtins.print") as output:
            self.assertEqual(aw.run(self.root, "doctor"), 0)
        self.assertIn("fresh client session", output.call_args.args[0])
        self.assertEqual(self.snapshot(), saved)

    def test_dry_run_and_collision(self):
        aw.run(self.root, "install", "agy", True)
        self.assertEqual(list(self.root.iterdir()), [])
        aw.run(self.root, "install", "agy")
        saved = self.snapshot()
        aw.run(self.root, "uninstall", dry_run=True)
        with self.assertRaises(ValueError):
            aw.run(self.root, "install", "all")
        self.assertEqual(self.snapshot(), saved)

    def test_tamper_stops_before_writes(self):
        aw.run(self.root, "install", "codex")
        self.spec.write_bytes(b"changed")
        saved = self.snapshot()
        for action in ("doctor", "update", "uninstall"):
            with self.assertRaises(ValueError):
                aw.run(self.root, action)
            self.assertEqual(self.snapshot(), saved)

    def test_markers_and_empty_entry(self):
        self.entry.touch()
        aw.run(self.root, "install", "codex")
        saved = self.entry.read_bytes()
        self.entry.write_bytes(saved + aw.START)
        with self.assertRaises(ValueError):
            aw.run(self.root, "update")
        self.entry.write_bytes(saved)
        aw.run(self.root, "uninstall")
        self.assertEqual(self.entry.read_bytes(), b"")

    def test_unknown_file_survives(self):
        aw.run(self.root, "install", "claude")
        private = self.spec.parent / "private.local.json"
        private.write_bytes(b"mine")
        aw.run(self.root, "uninstall")
        self.assertEqual(private.read_bytes(), b"mine")

    def test_rollback(self):
        real = aw.replace
        def fail_once(path, data):
            if path == self.entry and data is not None:
                raise OSError("test failure")
            real(path, data)
        with patch.object(aw, "replace", fail_once), self.assertRaises(OSError):
            aw.run(self.root, "install", "codex")
        self.assertEqual(list(self.root.iterdir()), [])

    def test_global_and_link_refusal(self):
        with self.assertRaises(ValueError):
            aw.root_path(Path.home())
        other = self.root / "other"
        other.touch()
        self.entry.hardlink_to(other)
        with self.assertRaises(ValueError):
            aw.run(self.root, "install", "codex")
        self.assertEqual(other.read_bytes(), b"")

    def test_relative_parent(self):
        child = self.root / "child"
        child.mkdir()
        self.assertEqual(aw.root_path(child / ".."), self.root)

    def test_upgrade(self):
        original = aw.adapt.public_bytes
        current = aw.VERSION
        def older(name):
            data = original(name)
            return data.replace(current.encode(), b"0.3.9") if name == "SPEC.md" else data
        with patch.object(aw.adapt, "public_bytes", older), patch.object(aw, "VERSION", "0.3.9"):
            aw.run(self.root, "install", "all")
        self.assertGreater(aw.run(self.root, "update"), 0)
        self.assertEqual(self.spec.read_bytes(), original("SPEC.md"))
        self.assertEqual(aw.run(self.root, "doctor"), 0)

    def test_checkout_line_endings(self):
        for newline in (b"\r\n", b"\n"):
            self.entry.write_bytes(b"notes\r\n")
            aw.run(self.root, "install", "all")
            for path, data in self.snapshot().items():
                (self.root / path).write_bytes(aw.lf(data).replace(b"\n", newline))
            with self.entry.open("ab") as f:
                f.write(b"user\r\n")
            aw.run(self.root, "doctor")
            aw.run(self.root, "update")
            aw.run(self.root, "uninstall")
            self.assertEqual(self.entry.read_bytes(), b"notes" + newline + b"user\r\n")

    def test_other_client_link_ignored(self):
        other = self.root / "other"
        other.write_bytes(b"mine")
        (self.root / "CLAUDE.md").hardlink_to(other)
        aw.run(self.root, "install", "codex")
        for action in ("doctor", "update", "uninstall"):
            aw.run(self.root, action)
        self.assertEqual(other.read_bytes(), b"mine")

    def test_reinstall_and_collision(self):
        aw.run(self.root, "install", "claude")
        note = self.spec.parent / "rules" / "note"
        note.write_bytes(b"mine")
        aw.run(self.root, "uninstall")
        aw.run(self.root, "install", "codex")
        aw.run(self.root, "uninstall")
        self.assertEqual(note.read_bytes(), b"mine")
        self.spec.write_bytes(b"occupied")
        saved = self.snapshot()
        with self.assertRaisesRegex(ValueError, "SPEC.md"):
            aw.run(self.root, "install", "all")
        self.assertEqual(saved, self.snapshot())

    def test_legacy_crlf_digest(self):
        import hashlib
        data = b"hello\r\nworld\r\n"
        self.assertTrue(aw.matches(aw.lf(data), hashlib.sha256(data).hexdigest()))
        self.assertFalse(aw.matches(b"edited", aw.digest(data)))

    def test_custom_global_home(self):
        with patch.dict(aw.os.environ, {"CODEX_HOME": str(self.root)}):
            with self.assertRaises(ValueError):
                aw.run(self.root, "install", "all")

    def test_old_windows_template_checked_out_as_lf(self):
        import hashlib
        block = b"\n\n" + aw.START + b"\nA\r\nB\n" + aw.END + b"\n"
        digest = hashlib.sha256(block).hexdigest()
        self.assertEqual(aw.parse_entry(b"mine" + aw.lf(block), digest, "entry"), (b"mine", b""))
        with self.assertRaises(ValueError):
            aw.parse_entry(aw.lf(block).replace(b"\nB", b"\nC"), digest, "entry")

    def test_failure_keeps_preexisting_directories(self):
        rules = self.spec.parent / "rules"
        rules.mkdir(parents=True)
        with patch.object(aw, "replace", side_effect=OSError("failed")), self.assertRaises(OSError):
            aw.run(self.root, "install", "codex")
        self.assertTrue(rules.is_dir())
        self.assertEqual(self.snapshot(), {})
