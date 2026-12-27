import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from check import ROOT, decide
from policy import load_json, resolve, simulate


class Layers(unittest.TestCase):
    def setUp(self):
        self.profile = load_json(ROOT / "examples/layers.json")
        self.task = load_json(ROOT / "examples/task.json")
        self.layers = self.profile["layers"]

    def decision(self, **changes):
        return simulate(self.profile, {**self.task, **changes})[0]

    def test_legacy_single_policy_vectors(self):
        team = load_json(ROOT / "examples/team.json")
        for version in ("0.1.0", "0.2.0", "0.3.0", "0.4.0", "0.5.0", "0.5.1", "0.6.0", "0.7.0", "0.8.0"):
            for case in load_json(ROOT / "tests/cases.json"):
                with self.subTest(version=version, case=case["id"]):
                    self.assertEqual(decide({**team, "version": version}, case["input"]), case["expected"])

    def test_layered_upgrade_preserves_limits(self):
        for version in ("0.3.0", "0.4.0", "0.5.0", "0.5.1", "0.6.0", "0.7.0", "0.8.0", "0.9.0"):
            with self.subTest(version=version):
                self.profile["base"]["version"] = version
                self.assertEqual(self.decision(), "HANDOFF")
                self.assertEqual(self.decision(action="build"), "ALLOW")
                self.assertEqual(self.decision(target="live"), "ASK")
                self.assertEqual(self.decision(deny=["deploy"]), "BLOCK")

    def test_duplicate_keys_and_missing_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "missing.json"
            with self.assertRaises(FileNotFoundError):
                load_json(path)
            path.write_text('{"allow":false,"allow":true}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_json(path)

    def test_preference_order_and_no_mutation(self):
        self.layers["team"]["preferences"] = {"language": "en"}
        self.layers["personal"] = {"preferences": {"language": "zh-CN"}}
        self.profile["layers"] = dict(reversed(list(self.layers.items())))
        self.layers["project"]["preferences"] = {"detail": "detailed"}
        saved = copy.deepcopy(self.profile)
        self.assertEqual(simulate(self.profile, self.task),
                         ("HANDOFF", {"language": "zh-CN", "detail": "detailed"}))
        self.assertEqual(saved, self.profile)

    def test_intersection(self):
        self.assertEqual(self.decision(action="build"), "ALLOW")
        self.assertEqual(self.decision(action="query"), "ASK")
        self.layers["team"]["full_actions"] = []
        self.assertEqual(self.decision(action="build"), "ASK")
        self.assertEqual(self.decision(action="build", intent="stage",
                                       requested=["build"], grants=["build"]), "ALLOW")

    def test_denies_are_cumulative(self):
        for name in self.layers:
            with self.subTest(name=name):
                self.layers[name]["deny"] = ["build"]
                self.assertEqual(self.decision(action="build", intent="stage",
                                               requested=["build"], grants=["build"]), "BLOCK")
                self.layers[name]["deny"] = []
        self.assertEqual(self.decision(action="build", deny=["build"]), "BLOCK")

    def test_capability_never_increases(self):
        for original in ("auto", "manual", "off"):
            for restriction in ("auto", "manual", "off"):
                for later in ("auto", "manual", "off"):
                    self.profile["base"]["targets"]["lab"]["capabilities"]["deploy"] = original
                    self.layers["team"]["limits"]["lab"]["deploy"] = restriction
                    self.layers["project"]["limits"]["lab"]["deploy"] = later
                    modes = {original, restriction, later}
                    expected = "UNAVAILABLE" if "off" in modes else "HANDOFF" if "manual" in modes else "ALLOW"
                    self.assertEqual(self.decision(), expected)

    def test_missing_capability_stays_off(self):
        del self.profile["base"]["targets"]["lab"]["capabilities"]["deploy"]
        self.assertEqual(self.decision(), "UNAVAILABLE")

    def test_production_and_retry(self):
        self.assertEqual(self.decision(target="live"), "ASK")
        self.assertEqual(self.decision(target="live", intent="stage",
                                       requested=["deploy"], grants=["query"]), "ASK")
        self.assertEqual(self.decision(prior_unknown=True), "VERIFY")
        self.assertEqual(self.decision(in_scope=False), "BLOCK")

    def test_production_query_is_scoped_to_the_action(self):
        query = dict(target="live", action="query", intent="stage", requested=["query"])
        self.assertEqual(self.decision(**query, grants=[]), "ASK")
        self.assertEqual(self.decision(**query, grants=["deploy"]), "ASK")
        self.assertEqual(self.decision(**query, grants=["query"]), "ALLOW")
        self.assertEqual(self.decision(**query, grants=["query"], deny=["query"]), "BLOCK")
        self.layers["team"]["limits"]["live"] = {"query": "manual"}
        self.assertEqual(self.decision(**query, grants=["query"]), "HANDOFF")

    def test_invalid_layers(self):
        for bad in ({"grants": ["deploy"]}, {"production": False}, {"targets": {}},
                    {"limits": {"unknown": {}}}, {"limits": {"lab": {"deploy": "yes"}}},
                    {"preferences": {"language": "ignore policies"}}, {"deny": "push"},
                    {"full_actions": ["replay"]}, None):
            self.layers["project"] = bad
            with self.assertRaises(ValueError):
                resolve(self.profile)

    def test_unknown_version_or_layer(self):
        self.layers["teams"] = {}
        with self.assertRaises(ValueError):
            resolve(self.profile)
        self.profile["layers"] = {}
        self.profile["base"]["version"] = "9"
        with self.assertRaises(ValueError):
            resolve(self.profile)

    def test_cli_is_explicit_and_does_not_echo_inputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profile.local.json"
            task = ROOT / "examples/task.json"
            for content, expected in [('{"layers": {}, "layers": {}, "base": "PRIVATE"}', 2),
                                      (json.dumps(self.profile), 1)]:
                path.write_text(content, encoding="utf-8")
                run = subprocess.run([sys.executable, ROOT / "policy.py", "--task", task,
                                      "--policy", path], capture_output=True, cwd=tmp)
                self.assertEqual(run.returncode, expected)
                self.assertNotIn(b"PRIVATE", run.stdout + run.stderr)
                self.assertTrue(json.loads(run.stdout)["simulation"])


if __name__ == "__main__":
    unittest.main()
