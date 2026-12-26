"""Resolve one explicitly supplied private profile and simulate a single action."""
import argparse
import json
import re
from pathlib import Path

from check import ACTIONS, FULL, VERSION, action_list, decide, valid_policy

ORDER = ("team", "personal", "project")
RANK = ("off", "manual", "auto")


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)


def require(condition):
    if not condition:
        raise ValueError("invalid policy")


def resolve(profile):
    require(isinstance(profile, dict) and set(profile) == {"base", "layers"})
    base, layers = profile["base"], profile["layers"]
    require(valid_policy(base) and base["version"] in ("0.3.0", "0.4.0", "0.5.0", VERSION))
    require(isinstance(layers, dict) and set(layers) <= set(ORDER))
    # Never modify the trusted input, even when a later layer is invalid.
    targets = {k: {**v, "capabilities": v["capabilities"].copy()}
               for k, v in base["targets"].items()}
    full = set(base["full_actions"])
    denied, preferences = set(), {}
    for name in ORDER:
        if name not in layers:
            continue
        layer = layers[name]
        require(isinstance(layer, dict) and
                set(layer) <= {"deny", "full_actions", "limits", "preferences"})
        deny = layer.get("deny", [])
        require(action_list(deny))
        denied.update(deny)
        if "full_actions" in layer:
            allowed = layer["full_actions"]
            require(action_list(allowed) and set(allowed) <= FULL)
            full.intersection_update(allowed)
        limits = layer.get("limits", {})
        require(isinstance(limits, dict))
        for target, values in limits.items():
            require(target in targets and isinstance(values, dict))
            caps = targets[target]["capabilities"]
            for action, cap in values.items():
                require(action in ACTIONS and cap in RANK)
                if RANK.index(cap) < RANK.index(caps.get(action, "off")):
                    caps[action] = cap
        prefs = layer.get("preferences", {})
        require(isinstance(prefs, dict) and set(prefs) <= {"language", "detail"})
        require(prefs.get("detail", "brief") in ("brief", "normal", "detailed"))
        if "language" in prefs:
            require(isinstance(prefs["language"], str) and
                    re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*", prefs["language"]))
        preferences.update(prefs)
    return {"version": VERSION, "targets": targets, "full_actions": sorted(full)}, denied, preferences


def simulate(profile, task):
    team, denied, prefs = resolve(profile)
    if isinstance(task, dict) and action_list(task.get("deny")):
        task = {**task, "deny": sorted(denied.union(task["deny"]))}
    return decide(team, task), prefs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--task", type=Path, required=True)
    args = parser.parse_args()
    try:
        result, prefs = simulate(load_json(args.policy), load_json(args.task))
    except (OSError, ValueError, RecursionError):
        print(json.dumps({"simulation": True, "decision": "BLOCK", "error": "invalid or unreadable input"}))
        return 2
    print(json.dumps({"simulation": True, "decision": result, "preferences": prefs}))
    return 0 if result == "ALLOW" else 1


if __name__ == "__main__":
    raise SystemExit(main())
