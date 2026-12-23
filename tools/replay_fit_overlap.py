"""Replay the eight frozen exploratory SEABOR conditions; print a compact audit."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from fullform_correspondence import learn
from historical_word_grade import grade
from historical_word_replay import EDIT_SCALE, edit_cost, replay_grade, replay_scores


OUT = Path("results/feasibility/fit_overlap_20261130")
ORIGINAL = Path("tmp/fresh_words_20261130_custody")
INPUTS = Path("tmp/fit_overlap_20261130/inputs")
CONDITIONS = {f"{prefix}_{arm}" for prefix in ("a", "b1", "b2", "b3") for arm in ("high", "low")}


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii")


def load_canonical(raw):
    parsed = json.loads(raw)
    require(raw == compact(parsed) + b"\n", "Source does not use original canonical byte serialization")
    return parsed


def min_assignment(matrix):
    n = len(matrix)
    require(n > 0 and all(len(row) == n for row in matrix), "Invalid square cost matrix")
    # Each subset is reached after assigning the first popcount(subset) rows.
    best = [None] * (1 << n)
    best[0] = 0
    for used in range(len(best) - 1):
        row = matrix[used.bit_count()]
        for j, cost in enumerate(row):
            bit = 1 << j
            if used & bit:
                continue
            dest = used | bit
            candidate = best[used] + cost
            if best[dest] is None or candidate < best[dest]:
                best[dest] = candidate
    return best[-1]


def fit_loss(left, right, mapping):
    require(len(left) == len(right) == 11, "Unequal or wrong fitting sample sizes")
    matrix = [[edit_cost(a, b, mapping) for b in right] for a in left]
    return min_assignment(matrix) / (len(left) * EDIT_SCALE)


def actual_absences(answers, selected_choices):
    missing = {word for word in answers if answers[word]["relative"] == []}
    require(len(missing) == 2, "Requires two truly absent counterparts")
    if selected_choices is None:
        return {"wrong": 0, "abstain": len(missing)}
    require(set(answers) == set(selected_choices), "Incomplete word choices")
    abstained = sum(selected_choices[word] is None for word in missing)
    return {"wrong": len(missing) - abstained, "abstain": abstained}


def fixed_lists(original, treatment, roles, identical):
    require(original["query"] == treatment["query"] and original["lists"].keys() == treatment["lists"].keys(),
            "Changed panel layout or role IDs")
    for role, label in roles.items():
        old = original["lists"][label]
        new = treatment["lists"][label]
        require(len(new["fit"]) == 11 and len(new["held"]) == 7, "Unexpected enrolment")
        field = "held" if role not in ("foil1", "foil2") else None
        require(compact(old[field] if field else old) == compact(new[field] if field else new),
                "Changed held or unrelated list")
    if identical:
        require(compact(original) == compact(treatment), "A-high input differs from the original")


def method_summary(scores, key, graded, method):
    role_ids = key["roles"]
    genuine = graded["offers"]["genuine"]
    choice = genuine["selected"]
    selected = None if choice is None else scores[role_ids[choice]][method]["choices"]
    return {
        "end_to_end_on_two_true_absences": actual_absences(key["answers"], selected),
        "conditional": graded["conditional"]["relative"],
        "genuine_decision": genuine["list"], "selected_role": choice,
        "end_to_end": genuine["words"],
        "list_losses": {role: scores[role_ids[role]][method]["loss"] for role in ("relative", "foil1")},
        "other_decisions": {label: offer["list"] for label, offer in graded["offers"].items() if label != "genuine"},
    }


def replay(freeze_commit):
    manifest_path = OUT / "conditions.json"
    committed = subprocess.check_output(["git", "cat-file", "blob", f"{freeze_commit}:{manifest_path.as_posix()}"])
    require(committed == manifest_path.read_bytes(), "Working manifest differs from the frozen commitment")
    manifest = json.loads(committed)
    primary = json.loads((OUT / "results.json").read_bytes())
    require(CONDITIONS == set(manifest) == set(primary) == {p.stem for p in INPUTS.glob("*.json")},
            "Expected eight previously committed inputs and eight scored outputs")
    old_manifest = json.loads(Path("results/E2385/custody_manifest.json").read_bytes())
    source = (ORIGINAL / "masked.json").read_bytes()
    secret = (ORIGINAL / "grade_key.json").read_bytes()
    require(digest(source) == old_manifest["masked_sha256"] and digest(secret) == old_manifest["grade_key_sha256"],
            "Original inputs or already released key changed")
    original = load_canonical(source)
    keys = json.loads(secret)
    published = json.loads(Path("results/E2385/predictions.json").read_bytes())
    cutoffs = json.loads(Path("results/feasibility/fresh_words_20261130/development_cutoffs.json").read_bytes())
    inputs = {}
    for name in CONDITIONS:
        raw = (INPUTS / f"{name}.json").read_bytes()
        require(digest(raw) == manifest[name]["sha256"] == primary[name]["input_sha256"], "Wrong condition bytes")
        inputs[name] = load_canonical(raw)
    counts = {"conditions": 0, "candidate_method_losses": 0, "individual_choices_or_ties": 0,
              "conditional_grades": 0, "offer_grades": 0, "fit_assignments": 0, "unchanged_candidate_results": 0}
    conditions = {}
    for name, data in sorted(inputs.items()):
        panel, = data
        key = keys[panel]
        require(key["block"] == "SEABOR", "Unexpected historical block")
        roles = key["roles"]
        before, now = original[panel], data[panel]
        fixed_lists(before, now, roles, identical=name == "a_high")
        evaluated = replay_scores(data)
        predictions = evaluated[panel]
        summary = primary[name]
        prediction_hash = digest(compact(predictions))
        require(prediction_hash == summary["scores_sha256"], "Anonymous prediction digest mismatch")
        for label in predictions:
            if all(before["lists"][k] == now["lists"][k] for k in (now["query"], label)):
                require(predictions[label] == published[panel][label], "Unchanged E2385 candidate differs")
                counts["unchanged_candidate_results"] += 1
        independent = replay_grade(evaluated, {panel: key}, cutoffs)
        require(independent == grade(evaluated, {panel: key}, cutoffs), "Conditional or offer count differs")
        methods = independent[panel]["methods"]
        reviewed = {m: method_summary(predictions, key, g, m) for m, g in methods.items()}
        require(reviewed == summary["methods"], "Recorded grade or error count at true absences differs")
        left = list(now["lists"][roles["query"]]["fit"].values())
        for role in ("relative", "foil1"):
            right = list(now["lists"][roles[role]]["fit"].values())
            reestimated = fit_loss(left, right, learn(left, right))
            require(reestimated == summary["fit_only_loss"][role], "Input-only fit cost differs")
            counts["fit_assignments"] += 1
        for candidate in predictions.values():
            counts["candidate_method_losses"] += len(candidate)
            counts["individual_choices_or_ties"] += sum(len(scores["choices"]) for scores in candidate.values())
        counts["conditional_grades"] += sum(len(m["conditional"]) for m in methods.values())
        counts["offer_grades"] += sum(len(m["offers"]) for m in methods.values())
        counts["conditions"] += 1
        conditions[name] = {"scores_sha256": prediction_hash, "two_true_absences": {
            m: details["end_to_end_on_two_true_absences"] for m, details in reviewed.items()}}
    return {"manifest_sha256": digest(committed), "counts": counts, "conditions": conditions,
            "scope": "One exposed historical block reused across conditions. The sign-map fitter is shared."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze_commit", help="Git commit containing all eight frozen input digests")
    print(json.dumps(replay(parser.parse_args().freeze_commit), sort_keys=True, indent=2))
