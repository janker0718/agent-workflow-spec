"""Offline reference for the single-action subset of Agent Workflow Spec 0.9.0."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = "0.9.0"
LAYER_VERSIONS = ("0.3.0", "0.4.0", "0.5.0", "0.5.1", "0.6.0", "0.7.0", "0.8.0", VERSION)
POLICY_VERSIONS = ("0.1.0", "0.2.0", *LAYER_VERSIONS)
FULL = {"push", "merge", "build", "deploy", "verify", "repair", "create_fixture", "query"}
ACTIONS = FULL | {"replay", "edit_existing", "configure", "notify", "force_push", "bulk"}
FIELDS = {"target", "action", "intent", "requested", "grants", "deny", "in_scope", "prior_unknown"}


def action_list(value):
    return isinstance(value, list) and all(isinstance(a, str) and a in ACTIONS for a in value)


def valid_policy(team):
    if not isinstance(team, dict) or set(team) != {"version", "targets", "full_actions"}:
        return False
    if team["version"] not in POLICY_VERSIONS or not isinstance(team["targets"], dict):
        return False
    if not action_list(team["full_actions"]) or not set(team["full_actions"]) <= FULL:
        return False
    for name, env in team["targets"].items():
        if not name.strip() or not isinstance(env, dict) or set(env) != {"branch", "production", "capabilities"}:
            return False
        if type(env["production"]) is not bool or not isinstance(env["branch"], str) or not env["branch"].strip():
            return False
        caps = env["capabilities"]
        if not isinstance(caps, dict) or any(a not in ACTIONS or v not in ("auto", "manual", "off")
                                             for a, v in caps.items()):
            return False
    return True


def decide(team, task):
    if not valid_policy(team) or not isinstance(task, dict) or set(task) != FIELDS:
        return "BLOCK"
    if not all(action_list(task[k]) for k in ("requested", "grants", "deny")):
        return "BLOCK"
    if task["in_scope"] is not True or type(task["prior_unknown"]) is not bool:
        return "BLOCK"
    action, target, intent = task["action"], task["target"], task["intent"]
    if not all(isinstance(v, str) for v in (action, target, intent)):
        return "BLOCK"
    env = team["targets"].get(target)
    if not env or action not in ACTIONS or action in task["deny"] or intent not in ("stage", "full"):
        return "BLOCK"
    if task["prior_unknown"]:
        return "VERIFY"
    if intent == "stage":
        if action not in task["requested"]:
            return "BLOCK"
        if action not in task["grants"]:
            return "ASK"
    elif env["production"] or action not in team["full_actions"]:
        return "ASK"
    capability = env["capabilities"].get(action, "off")
    return {"manual": "HANDOFF", "auto": "ALLOW", "off": "UNAVAILABLE"}[capability]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", help="Show one test vector by id")
    args = parser.parse_args()
    team = json.loads((ROOT / "examples/team.json").read_text(encoding="utf-8"))
    cases = json.loads((ROOT / "tests/cases.json").read_text(encoding="utf-8"))
    if not cases or len({c["id"] for c in cases}) != len(cases):
        parser.error("Missing or duplicate test cases")
    if args.case is not None:
        cases = [c for c in cases if c["id"] == args.case]
        if not cases:
            parser.error("Unknown case")
    failures = 0
    for case in cases:
        actual = decide(team, case["input"])
        if args.case or actual != case["expected"]:
            print(json.dumps({**case, "actual": actual}, indent=2))
        failures += actual != case["expected"]
    print(f"{len(cases)-failures}/{len(cases)} passed (offline simulation)")
    return int(failures != 0)


if __name__ == "__main__":
    raise SystemExit(main())
