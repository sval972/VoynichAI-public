"""Independent replay of seven-word historical offers after prediction freeze.

The estimator's fitted sign correspondence is the only shared calculation.
Loss, assignment ties, list acceptance and word grading are recomputed here.
"""
from collections import Counter
from itertools import permutations
from math import sqrt

from fullform_correspondence import learn


SIZE = 7
EDIT_SCALE = 1_000_000
BASELINE_SCALE = 10**12


def edit_cost(source, target, mapping):
    """Suffix-distance recurrence; an unmapped source sign costs one substitution."""
    if not source or not target:
        raise ValueError("The frozen enrolment requires nonempty segment sequences")
    n = len(target)
    below = list(range(n, -1, -1))
    for remaining, sign in enumerate(reversed(source), 1):
        row = [0] * n + [remaining]
        for j in reversed(range(n)):
            different = sign not in mapping or mapping[sign] != target[j]
            row[j] = min(1 + below[j], 1 + row[j + 1], below[j + 1] + different)
        below = row
    return round(EDIT_SCALE * below[0] / max(len(source), n))


def project(word):
    return (word[0], word[(len(word) - 1) // 2], word[-1])


def fit_profile(forms):
    triples = list(map(project, forms))
    counts = [Counter(column) for column in zip(*triples, strict=True)]
    totals = counts[0] + counts[1] + counts[2]
    return {
        sign: (
            sqrt(total / (3 * len(triples))),
            tuple((column[sign] + 1) / (total + 3) for column in counts),
        )
        for sign, total in totals.items()
    }


def projected_cost(source, target, source_profile, target_profile, method):
    if method == "length":
        return abs(len(source) - len(target)) * BASELINE_SCALE
    if method not in ("position", "frequency"):
        raise ValueError("Unrecognized projected baseline")
    losses = []
    for x, y in zip(project(source), project(target), strict=True):
        if x not in source_profile or y not in target_profile:
            losses.append(1.0)
            continue
        left_freq, left_positions = source_profile[x]
        right_freq, right_positions = target_profile[y]
        difference = abs(left_freq - right_freq)
        if method == "position":
            positional = sum(abs(l - r) for l, r in zip(left_positions, right_positions, strict=True))
            difference = difference / 2 + positional / 4
        losses.append(difference)
    return round(BASELINE_SCALE * round(sum(losses) / 3, 12))


def exhaustive(cost, left, right, scale):
    """Keep an edge only if it appears in every minimum-cost permutation."""
    if len(left) != SIZE or len(right) != SIZE or len(cost) != SIZE or any(len(row) != SIZE for row in cost):
        raise ValueError("Replay requires exactly seven words per list")
    best = None
    common = []
    for columns in permutations(range(SIZE)):
        total = sum(row[col] for row, col in zip(cost, columns, strict=True))
        if best is None or total < best:
            best, common = total, list(columns)
        elif total == best:
            common = [old if old == col else None for old, col in zip(common, columns, strict=True)]
    choices = {word: None if col is None else right[col] for word, col in zip(left, common, strict=True)}
    return {"loss": best / (SIZE * scale), "choices": choices}


def replay_scores(masked, phase="held"):
    result = {}
    for panel, data in masked.items():
        source = data["lists"][data["query"]]
        queries = source[phase]
        left_fit = list(source["fit"].values())
        query_profile = fit_profile(left_fit)
        result[panel] = {}
        for label, candidate in data["lists"].items():
            if label == data["query"]:
                continue
            targets = candidate[phase]
            right_fit = list(candidate["fit"].values())
            if len(left_fit) != len(right_fit):
                raise ValueError("Unequal fitting pools")
            target_profile = fit_profile(right_fit)
            mapping = learn(left_fit, right_fit)
            primary = [[edit_cost(q, t, mapping) for t in targets.values()] for q in queries.values()]
            scores = {"full": exhaustive(primary, list(queries), list(targets), EDIT_SCALE)}
            for method in ("position", "length", "frequency"):
                matrix = [
                    [projected_cost(q, t, query_profile, target_profile, method) for t in targets.values()]
                    for q in queries.values()
                ]
                scores[method] = exhaustive(matrix, list(queries), list(targets), BASELINE_SCALE)
            result[panel][label] = scores
    return result


def grade_words(choices, key, truth_role):
    if set(choices) != set(key) or len(choices) != SIZE:
        raise ValueError("Every one of seven queries must be accounted for")
    ambiguous = {word for word, choice in choices.items() if choice is None}
    valid = {word: set(truth[truth_role]) if truth_role else set() for word, truth in key.items()}
    missing = {word for word, allowed in valid.items() if not allowed}
    hits = {word for word, allowed in valid.items() if word not in ambiguous and choices[word] in allowed}
    return {
        "correct": len(hits), "wrong": SIZE - len(ambiguous) - len(hits), "abstain": len(ambiguous),
        "missing": len(missing), "wrong_on_missing": len(missing - ambiguous),
        "abstain_on_missing": len(missing & ambiguous),
    }


def replay_grade(predictions, key, cutoffs):
    if predictions.keys() != key.keys():
        raise ValueError("Panel mismatch")
    graded = {}
    for panel, data in key.items():
        roles, answers = data["roles"], data["answers"]
        roles_used = {"query", "copy", "relative", "broken", "foil1", "foil2"}
        if set(roles) != roles_used or len(set(roles.values())) != len(roles_used):
            raise ValueError("Incomplete or duplicated role")
        if set(predictions[panel]) != {roles[r] for r in roles_used - {"query"}}:
            raise ValueError("Incomplete or excess candidate scores")
        methods = {}
        for method, limit in cutoffs.items():
            scores = {r: predictions[panel][roles[r]][method] for r in roles_used - {"query"}}
            conditional = {r: grade_words(scores[r]["choices"], answers, r) for r in ("copy", "relative")}
            offers = {}
            for name, compared, true in [
                ("genuine", "relative", "relative"), ("identity", "copy", "copy"),
                ("broken", "broken", None), ("unrelated", "foil2", None),
            ]:
                selected = None
                for first, other in [(compared, "foil1"), ("foil1", compared)]:
                    if scores[first]["loss"] < limit and scores[first]["loss"] < scores[other]["loss"]:
                        selected = first
                if selected is None:
                    outcome = "abstain"
                    word_result = grade_words(dict.fromkeys(answers), answers, true)
                else:
                    outcome = "correct" if selected == true else "wrong"
                    word_result = grade_words(scores[selected]["choices"], answers, true if selected == true else None)
                offers[name] = {"list": outcome, "selected": selected, "words": word_result}
            methods[method] = {"conditional": conditional, "offers": offers}
        graded[panel] = {"block": data["block"], "methods": methods}
    return graded


def replay_decision(panel):
    methods = panel["methods"]
    primary = methods["full"]
    competitors = [summary for method, summary in methods.items() if method != "full"]
    relative = primary["conditional"]["relative"]
    genuine = primary["offers"]["genuine"]
    words = genuine["words"]
    margin = words["correct"] - words["wrong"]
    rivals = [other["offers"]["genuine"]["words"] for other in competitors]
    return {
        "identity": primary["offers"]["identity"]["list"] == "correct" and primary["conditional"]["copy"]["correct"] >= 4,
        "conditional": relative["correct"] >= 3 and relative["correct"] > relative["wrong"]
        and all(relative["correct"] - other["conditional"]["relative"]["correct"] >= 2 for other in competitors),
        "end_to_end": genuine["list"] == "correct" and words["correct"] >= 3 and margin >= 1
        and all(margin - (other["correct"] - other["wrong"]) >= 2 for other in rivals),
        "refusals": primary["offers"]["unrelated"]["list"] == primary["offers"]["broken"]["list"] == "abstain",
    }
