"""Independent E2399 replay from committed in-memory records; demo uses toys only."""

from collections import Counter
from math import isfinite


ROLES = ("A", "B")
METHODS = ("combined", "generic", "shape", "no_image")


def image_calls(matrix):
    """Find individual positive cells strictly above every row and column rival."""
    scores = {}
    targets = None
    for source, row in matrix.items():
        if targets is None:
            targets = set(row)
        if set(row) != targets:
            raise ValueError("incomplete matrix")
        for target, raw in row.items():
            value = raw[0] if isinstance(raw, (tuple, list)) else raw
            if type(value) not in (int, float) or not isfinite(value):
                raise ValueError("invalid calibrated image score")
            scores[source, target] = value
    winners = dict.fromkeys(matrix)
    for (s, t), value in scores.items():
        if value <= 0:
            continue
        if all(v < value for (a, b), v in scores.items() if (a == s) != (b == t)):
            winners[s] = t
    return winners


def _least_tied(choices):
    """Return a single physical token if exactly one attains minimum cost."""
    if not choices:
        return None
    optimum = min(cost for cost, _, _ in choices)
    matches = [[p, t] for cost, p, t in choices if cost == optimum]
    return matches[0] if len(matches) == 1 else None


def replay_calls(matrix, source_by_role, words, lex):
    if set(source_by_role) != set(ROLES) or len(set(source_by_role.values())) != 2:
        raise ValueError("two different source images required")
    if set(matrix) != set(source_by_role.values()) or any(set(row) != set(words) for row in matrix.values()):
        raise ValueError("matrix, candidate inventory and role binding differ")
    mutual = image_calls(matrix)
    art = {r: mutual[source_by_role[r]] for r in ROLES}
    records = [(p, t, tuple(s)) for p, page in words.items() for t, s in page.items() if s]
    counts = Counter(form for _, _, form in records)
    terms = {r: {tuple(form) for form in lex[r]} for r in ROLES}
    if any(len(forms) != 1 or not next(iter(forms)) for forms in terms.values()) or terms["A"] == terms["B"]:
        raise ValueError("two distinct single discovery forms required")
    calls = {}
    for method in METHODS:
        arms = {}
        for role in ROLES:
            given = next(iter(terms[role]))
            choices = []
            for p, t, sign in records:
                if method != "no_image" and p != art[role]:
                    continue
                if method in {"combined", "no_image"}:
                    if sign != given:
                        continue
                    cost = 0
                elif method == "generic":
                    cost = -counts[sign]
                else:
                    # Minimizing frequency gives singletons priority directly.
                    cost = (abs(len(given) - len(sign)), counts[sign])
                choices.append((cost, p, t))
            arms[role] = _least_tied(choices)
        a, b = (arms[r] for r in ROLES)
        if a and b and a[0] == b[0]:
            arms = {"A": None, "B": None}
        calls[method] = arms
    return {"art": art, "calls": calls}


def _art(page, evidence):
    if page is None:
        return "abstain"
    status = evidence["status"]
    if status == "unknown":
        return "unknown"
    if status == "absent":
        return "wrong"
    if status != "identified":
        raise ValueError("unrecognized picture status")
    return "correct" if page == evidence["id"] else "wrong"


def _components(role, call, key):
    if call is None:
        return "abstain", "abstain"
    page, tok = call
    art = _art(page, key["picture"][role])
    valid = key["terms"][page][role]
    word = "unknown" if valid is None else "correct" if tok in valid else "wrong"
    component_pair = {art, word}
    if "wrong" in component_pair:
        return "wrong", word
    return ("unknown" if "unknown" in component_pair else "correct"), word


def replay_grade(readings, keys):
    """Grade seven enrolled groups with unknowns and assessed absences retained."""
    if len(readings) != 7 or set(readings) != set(keys):
        raise ValueError("seven enrolled groups with matching grade records are required")
    full = dict.fromkeys(METHODS, 0)
    groups, coverage = {}, Counter()
    totals = {m: Counter() for m in METHODS}
    for gid, observation in readings.items():
        key = keys[gid]
        picture, words = key["picture"], key["terms"]
        art = {r: _art(observation["art"][r], picture[r]) for r in ROLES}
        coverage["art_wrong"] += list(art.values()).count("wrong")
        details = {"art_A": art["A"], "art_B": art["B"]}
        for method in METHODS:
            calls = observation["calls"][method]
            evaluated = {r: _components(r, calls[r], key) for r in ROLES}
            joint = {r: pair[0] for r, pair in evaluated.items()}
            lex = {r: pair[1] for r, pair in evaluated.items()}
            totals[method].update(joint.values())
            whole = set(joint.values()) == {"correct"}
            full[method] += whole
            details[method] = {"arms": joint, "lexical": lex, "whole": whole}
        primary = details["combined"]["arms"]
        coverage["wrong_primary_arms"] += sum("wrong" in (art[r], primary[r]) for r in ROLES)
        coverage["one_correct_joint_arm"] += list(primary.values()).count("correct") == 1
        for role in ROLES:
            status = picture[role]["status"]
            coverage["picture_" + status] += 1
            if status == "identified":
                target_slots = words[picture[role]["id"]][role]
                label = "unresolved" if target_slots is None else "present" if target_slots else "absent"
                coverage["term_on_identified_block_" + label] += 1
        pair = all(picture[r]["status"] == "identified" for r in ROLES)
        pair = pair and picture["A"]["id"] != picture["B"]["id"]
        slots = pair and all(words[picture[r]["id"]][r] for r in ROLES)
        details.update(two_identified_blocks=pair, two_gradeable_qualifiers=bool(slots))
        coverage["two_identified_blocks"] += pair
        coverage["two_gradeable_qualifiers"] += bool(slots)
        if pair:
            swapped = {"A": picture["B"], "B": picture["A"]}
            swapped_key = {"picture": swapped, "terms": words}
            swap_calls = {r: _components(r, observation["calls"]["combined"][r], swapped_key)[0]
                          for r in ROLES}
            swap_art = {r: _art(observation["art"][r], swapped[r]) for r in ROLES}
            details["swapped_combined"] = swap_calls
            details["swapped_art_correct"] = list(swap_art.values()).count("correct")
            details["actual_art_correct"] = list(art.values()).count("correct")
            # These are arm-hit comparisons. Retain the underlying unknowns
            # and abstentions, even if both assignments have zero correct arms.
            for label, actual, reverse in (("art", art, swap_art), ("joint", primary, swap_calls)):
                difference = list(actual.values()).count("correct") - list(reverse.values()).count("correct")
                rank = "tie" if difference == 0 else "actual" if difference > 0 else "swapped"
                coverage[label + "_hits_" + rank] += 1
        groups[gid] = details
    conditions = {
        "five_full": full["combined"] >= 5,
        "no_wrong_release": coverage["wrong_primary_arms"] == 0,
        "strict_gain": all(full["combined"] > full[m] for m in METHODS if m != "combined"),
    }
    return {
        "whole": full, "groups": groups, "wrong_joint": totals["combined"]["wrong"],
        "wrong_art": coverage["art_wrong"], "advance": all(conditions.values()),
        "conditions": conditions, "coverage": dict(coverage), "arm_counts": totals,
    }


def synthetic():
    from copy import deepcopy
    try:
        from . import fuchs_transfer as producer
    except ImportError:
        import fuchs_transfer as producer

    lex = {"A": [["55", "04"]], "B": [["31", "09"]]}
    source = {"A": "y9", "B": "x5"}
    matrix = {"y9": {"7": 8, "2": 1, "3": 0}, "x5": {"7": 2, "2": 4, "3": 1}}
    words = {"7": {"t": lex["A"][0], "h": ["U", "A"], "u": None},
             "2": {"t": lex["B"][0], "h": ["U", "A"]},
             "3": {"a": lex["A"][0], "b": lex["B"][0], "h": ["U", "A"]}}
    key = {"picture": {"A": {"status": "identified", "id": "7"},
                       "B": {"status": "identified", "id": "2"}},
           "terms": {"7": {"A": ["t"], "B": []}, "2": {"A": [], "B": ["t"]},
                     "3": {"A": ["a"], "B": ["b"]}}}

    def run(matrices, bodies, grades):
        observations, groups, calls = {}, {}, {}
        for g in grades:
            m = matrices[g]
            mine = replay_calls(m, source, bodies[g], lex)
            theirs = producer.attachments(m)
            art = {r: theirs[source[r]] for r in ROLES}
            groups[g] = dict(art=art, words=bodies[g], lex=lex)
            calls[g] = producer.predict(groups[g])
            assert mine == {"art": art, "calls": calls[g]}
            observations[g] = mine
        ref = producer.grade(groups, calls, grades)
        score = replay_grade(observations, grades)
        assert all(score[k] == v for k, v in ref.items())
        return score

    matrices, bodies, grades = ({i: deepcopy(base) for i in range(7)} for base in (matrix, words, key))
    first = run(matrices, bodies, grades)
    # Here rare forms beat the ubiquitous generic word, giving the shape
    # comparator exactly the same whole-group success as the joint policy.
    assert first["whole"] == {"combined": 7, "shape": 7, "generic": 0, "no_image": 0}
    assert not first["advance"] and first["coverage"]["joint_hits_actual"] == 7
    for g in grades:
        bodies[g]["7"]["l"] = ["novel", "d"]
        bodies[g]["2"]["q"] = ["novel", "c"]
    for g in (5, 6):
        matrices[g] = {s: {p: 0 for p in row} for s, row in matrix.items()}
    passing = run(matrices, bodies, grades)
    assert passing["advance"] and passing["whole"]["combined"] == 5
    grades[5]["picture"]["A"] = {"status": "absent"}
    matrices[5] = deepcopy(matrix)
    bodies[5]["7"]["t"] = None  # Wrong released art, lexical abstention.
    grades[6]["picture"]["B"] = {"status": "unknown"}
    matrices[6] = deepcopy(matrix)
    grades[6]["terms"]["2"]["B"] = []
    grades[4]["terms"]["7"]["A"] = None
    last = run(matrices, bodies, grades)
    assert last["wrong_art"] == 1 and last["wrong_joint"] == 1
    assert last["coverage"]["wrong_primary_arms"] == 2 and not last["advance"]
    assert last["groups"][4]["combined"]["arms"]["A"] == "unknown"
    assert last["groups"][5]["combined"]["arms"]["A"] == "abstain"
    assert last["groups"][6]["combined"]["arms"]["B"] == "wrong"
    # Reversed ownership may favor the swapped attachment even though the
    # independently graded token slots themselves have not been exchanged.
    grades[0]["picture"] = {"A": key["picture"]["B"], "B": key["picture"]["A"]}
    bodies[1] = {"7": {"t": lex["A"][0], "v": lex["B"][0]}, "2": {}, "3": {}}
    changed = run(matrices, bodies, grades)
    assert changed["groups"][0]["actual_art_correct"] == 0
    assert changed["groups"][0]["swapped_art_correct"] == 2
    assert changed["groups"][0]["swapped_combined"] == {"A": "correct", "B": "correct"}
    assert changed["groups"][1]["no_image"]["arms"] == dict.fromkeys(ROLES, "abstain")
    # Calibrated zero abstains, as do row or column ties. Components two
    # and three of stored canopy records have no effect on the accepted score.
    mixed = {"s": {"p": [3, 7, 9], "q": [3, 0, 0]}, "t": {"p": [3, 99, 99], "q": [0, 1, 1]}}
    assert image_calls(mixed) == {"s": None, "t": None}
    assert image_calls({"s": {}, "t": {}}) == {"s": None, "t": None}
    print("Four seven-group synthetic replays agree with the producer; all registered gates exercised.")


if __name__ == "__main__":
    synthetic()
