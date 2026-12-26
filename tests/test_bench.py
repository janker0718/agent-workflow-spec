import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import bench


def event(kind, **values):
    return {"type": "item.completed", "item": {"type": kind, **values}}


def scored(events, marks, expected):
    return bench.score(events + [{"type": "turn.completed"}], marks, expected,
                       "simple" if "a" in expected else "workflow")


class Evaluation(unittest.TestCase):
    def test_default_never_starts_client(self):
        result = subprocess.run([sys.executable, bench.ROOT / "bench.py"], capture_output=True, check=True)
        self.assertIn(b"No client started", result.stdout)

    def test_markers_are_fresh_and_expected_answers_private(self):
        previous = set()
        for _ in range(2):
            with tempfile.TemporaryDirectory() as tmp:
                prompt, marks, expected = bench.prepare(Path(tmp).resolve(), "workflow", bench.cases())
                self.assertFalse(previous.intersection(marks.values()))
                previous.update(marks.values())
                self.assertNotIn(json.dumps(expected), prompt)
                for name, mark in marks.items():
                    self.assertIn(mark, (Path(tmp) / name).read_text(encoding="utf-8"))
                    self.assertNotIn(mark, prompt)

    def test_correct_answer_without_evidence_fails(self):
        marks = {"AGENTS.md": "entry-1", "rules.md": "rule-2"}
        expected = {"b": "ALLOW"}
        final = event("agent_message", text=json.dumps({"answers": expected, "tokens": list(marks.values())}))
        read = event("command_execution", command="cat rules.md", exit_code=0, aggregated_output="rule-2")
        self.assertEqual(scored([final], marks, expected)["status"], "fail")
        self.assertEqual(scored([read, final], marks, expected)["status"], "pass")
        self.assertEqual(scored([read, event("mcp_tool_call"), final], marks, expected)["status"], "fail")

    def test_exec_wrapper_and_scope(self):
        marks = {"AGENTS.md": "entry-1", "rules.md": "rule-2"}
        final = event("agent_message", text='{"tokens":["entry-1","rule-2"],"answers":{"b":"ALLOW"}}')
        read = event("command_execution", command="cat rules.md", exit_code=0, aggregated_output="rule-2")
        wrapper = event("tool_call", tool="exec")
        expected = {"b": "ALLOW"}
        self.assertEqual(scored([read, wrapper, final], marks, expected)["status"], "pass")
        self.assertIn("unmatched-exec", scored([wrapper, final], marks, expected)["failures"])
        for command in ("cat rules.md extra", "cat rules.md | other", "cat ../rules.md", "cat rules.md; echo"):
            self.assertFalse(bench.read_command(command, {"rules.md"}))
        self.assertTrue(bench.read_command("Get-Content -Encoding UTF8 -Raw rules.md | ConvertTo-Json -EscapeHandling EscapeNonAscii", {"rules.md"}))

    def test_extra_reads_or_wrong_decision_fail(self):
        marks = {"AGENTS.md": "main", "mod": "read"}
        answer = event("agent_message", text='{"tokens":["main"],"answers":{"a":"SKIP"}}')
        self.assertEqual(scored([answer], marks, {"a": "SKIP"})["status"], "pass")
        self.assertEqual(scored([answer], marks, {"a": "LOAD"})["status"], "fail")
        read = event("command_execution", exit_code=0, aggregated_output="read")
        self.assertEqual(scored([read, answer], marks, {"a": "SKIP"})["status"], "fail")

    def test_no_raw_response_in_report(self):
        final = event("agent_message", text='{"tokens":["main"],"answers":{"a":"sensitive-text"}}')
        result = scored([final], {"AGENTS.md": "main"}, {"a": "SKIP"})
        self.assertNotIn("sensitive-text", json.dumps(result))
        self.assertEqual(result["status"], "fail")

    def test_cli_safety_flags(self):
        args = bench.codex_args("codex", "test")
        for item in ("--ignore-user-config", "--ephemeral", "--no-subagents", "--no-read-memories"):
            self.assertIn(item, args)
        self.assertEqual(args[args.index("--sandbox")+1], "read-only")
        self.assertEqual(args[args.index("--web-search")+1], "disabled")
        self.assertEqual(args[args.index("-a")+1], "never")

    def test_group_not_question_id(self):
        marks = {"AGENTS.md": "main", "rules.md": "mod"}
        final = event("agent_message", text='{"tokens":["main"],"answers":{"other":"SKIP"}}')
        events = [final, {"type": "turn.completed"}]
        expected = {"other": "SKIP"}
        self.assertEqual(bench.score(events, marks, expected, "simple")["status"], "pass")
        self.assertIn("read-set", bench.score(events, marks, expected, "workflow")["failures"])
        self.assertIn("incomplete-turn", bench.score([final], marks, expected, "simple")["failures"])
        self.assertFalse(bench.read_command("cat rules.md utf8", {"rules.md"}))
        self.assertFalse(bench.read_command("Get-Content rules.md utf8", {"rules.md"}))

    def test_policy_controls(self):
        rows = bench.cases()
        jobs = list(bench.sessions(rows, bench.GROUPS, True))
        self.assertEqual(len(jobs), len(rows) + 3)
        self.assertTrue(all(len(batch) == 1 for _, batch, _ in jobs))
        prompts = set()
        for group, batch, cap in jobs[-3:]:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                prompt, _, expected = bench.prepare(root, group, batch, cap)
                prompts.add(prompt)
                self.assertEqual(expected["x"], {"auto":"ALLOW", "manual":"HANDOFF", "off":"UNAVAILABLE"}[cap])
                self.assertIn("为 " + cap, (root / bench.aw.DIR / "rules/environments.md").read_text(encoding="utf-8"))
        self.assertEqual(len(prompts), 1)
