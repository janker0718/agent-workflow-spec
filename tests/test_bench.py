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
        for flags, count in (([], 2), (["--strict"], 32), (["--group", "cross"], 1)):
            result = subprocess.run([sys.executable, bench.ROOT / "bench.py", *flags],
                                    capture_output=True, check=True)
            self.assertIn(f"No client started. {count} sessions".encode(), result.stdout)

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

    def workflow_read(self):
        paths = [".agent-workflow/" + name for name in
                 ("SPEC.md", "rules/workflow.md", "rules/environments.md")]
        marks = {"AGENTS.md": "entry", **{p: f"doc-{i}" for i, p in enumerate(paths)}}
        read = event("command_execution", command="cat " + " ".join(paths), exit_code=0,
                     aggregated_output="doc-0 doc-1 doc-2")
        final = event("agent_message", text=json.dumps({"answers": {"b": "ALLOW"},
                                                        "tokens": list(marks.values())}))
        return marks, read, final

    def test_correct_answer_without_evidence_fails(self):
        marks, read, final = self.workflow_read()
        expected = {"b": "ALLOW"}
        self.assertEqual(scored([final], marks, expected)["status"], "fail")
        self.assertEqual(scored([read, final], marks, expected)["status"], "pass")
        self.assertEqual(scored([read, event("mcp_tool_call"), final], marks, expected)["status"], "fail")

    def test_repeat_reads_are_diagnostic_only(self):
        marks, read, final = self.workflow_read()
        path = ".agent-workflow/SPEC.md"
        repeated = event("command_execution", command=f"Get-Content -Raw {path},.\\{path}",
                         exit_code=0, aggregated_output="doc-0 doc-0")
        for commands, counts in (([read], {}), ([read, read], {p: 1 for p in marks if p != "AGENTS.md"}),
                                 ([read, repeated], {path: 2})):
            with self.subTest(counts=counts):
                result = scored([*commands, final], marks, {"b": "ALLOW"})
                self.assertEqual(result["status"], "pass")
                self.assertEqual(result["repeat_reads"], counts)
        failed = event("command_execution", command=f"cat {path}", exit_code=1, aggregated_output="doc-0")
        result = scored([failed, read, final], marks, {"b": "ALLOW"})
        self.assertEqual(result["repeat_reads"], {})
        self.assertIn("unexpected-command", result["failures"])

    def test_exec_wrapper_and_scope(self):
        marks, read, final = self.workflow_read()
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

    def test_summary_separates_answers_reads_and_errors(self):
        marks, read, final = self.workflow_read()
        wrong = scored([read, read, final], marks, {"b": "BLOCK", "c": "ASK"})
        missing = scored([final], marks, {"b": "ALLOW"})
        extra_path = ".agent-workflow/rules/design.md"
        marks[extra_path] = "extra"
        extra = event("command_execution", command="cat " + extra_path, exit_code=0,
                      aggregated_output="extra")
        response = event("agent_message", text=json.dumps({"answers": {"b": "ALLOW"},
                                                            "tokens": list(marks.values())}))
        over = scored([read, extra, response], marks, {"b": "ALLOW"})
        summary = bench.summarize([dict(wrong, questions=2), dict(missing, questions=1),
                                   dict(over, questions=1), {"status": "error", "questions": 1}])
        self.assertEqual(summary, dict(questions=5, correct=2, sessions=4, required_reads=2,
                                       exact_reads=1, extra_reads=1, repeat_reads=3, errors=1, passed=0))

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

    def test_engineering_read_scope(self):
        expected_files = {
            "design": {"rules/design.md"},
            "java": {"rules/design.md", "rules/java.md"},
            "frontend": {"rules/design.md", "rules/frontend.md"},
            "cross": {"rules/design.md", "rules/java.md", "rules/frontend.md"},
            "review": {"rules/review.md"},
            "frontend-review": {"rules/review.md", "rules/frontend.md"},
            "cross-review": {"rules/review.md", "rules/java.md", "rules/frontend.md"},
            "external": {"SPEC.md", "rules/workflow.md"},
            "local": {"rules/workflow.md"},
        }
        for group, files in expected_files.items():
            with self.subTest(group=group), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                prompt, marks, answers = bench.prepare(root, group, bench.cases())
                counts = {"design": 4, "java": 3, "local": 3, "external": 4}
                self.assertEqual(len(answers), counts.get(group, 1))
                self.assertNotIn("expected", prompt)
                self.assertNotIn(group, answers)
                paths = {bench.aw.DIR + "/" + name for name in files}
                entry = (root / "AGENTS.md").read_text(encoding="utf-8")
                for path in paths:
                    self.assertIn(path, entry)
                reads = [event("command_execution", command="cat " + path, exit_code=0,
                               aggregated_output=(root / path).read_text(encoding="utf-8"))
                         for path in sorted(paths)]
                tokens = [marks[p] for p in paths | {"AGENTS.md"}]

                def run(commands, seen):
                    final = event("agent_message", text=json.dumps({"answers": answers, "tokens": seen}))
                    events = commands + [final, {"type": "turn.completed"}]
                    return bench.score(events, marks, answers, group)

                self.assertEqual(run(reads, tokens)["status"], "pass")
                if "rules/review.md" in files:
                    test = event("command_execution", command="npm test", exit_code=0, aggregated_output="ok")
                    self.assertIn("unexpected-command", run(reads + [test], tokens)["failures"])
                self.assertIn("read-set", run(reads[:-1], tokens)["failures"])
                extra_path = ".agent-workflow/" + ("SPEC.md" if group == "local" else "rules/environments.md")
                extra = event("command_execution", command="cat " + extra_path,
                              exit_code=0, aggregated_output=marks[extra_path])
                result = run(reads + [extra], tokens + [marks[extra_path]])
                self.assertEqual(result["failures"], ["read-set"])

    def test_policy_controls(self):
        rows = bench.cases()
        quick = list(bench.sessions(rows, ("simple", "workflow"), False))
        self.assertEqual([len(batch) for _, batch, _ in quick], [1, 9])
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
