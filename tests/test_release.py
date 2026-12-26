import unittest

import adapt
import release


class Packaging(unittest.TestCase):
    def test_public_content(self):
        source, kit = release.packages().values()
        self.assertEqual(set(kit), {*adapt.PUBLIC, "CLAUDE.md"})
        self.assertEqual(kit["CLAUDE.md"], kit["AGENTS.md"])
        self.assertFalse(any("runs/" in p or ".local." in p for p in source))

    def test_private_content_and_broken_links(self):
        for sample in ("sk-" + "x"*30, "C:" + "/Users/sample", "api_key" + "=abcdefghi",
                       "https://" + "10.1.2.3", "[missing](unknown.md)"):
            with self.assertRaisesRegex(ValueError, "AGENTS.md"):
                release.validate({"AGENTS.md": sample.encode()})

    def test_mismatched_version(self):
        files = {n: adapt.public_bytes(n) for n in release.SOURCE}
        files["SPEC.md"] = b"# Agent Workflow Spec 9.0.0"
        with self.assertRaisesRegex(ValueError, "versions"):
            release.validate(files)

    def test_kit_cannot_reference_source_only_doc(self):
        files = {n: adapt.public_bytes(n) for n in adapt.PUBLIC}
        files["AGENTS.md"] += b"[source](README.md)"
        with self.assertRaisesRegex(ValueError, "Missing local link"):
            release.check_content(files)
