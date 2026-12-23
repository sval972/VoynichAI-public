"""Stateless seven-group predictions and finite grading. Inputs use local opaque IDs."""
from collections import Counter
from pathlib import Path
import json

ROLES = ("A", "B")
READERS = ("combined", "no_image", "shape", "generic")


def unique_best(items):
    if not items:
        return None
    peak = max(items.values())
    best = [item for item, value in items.items() if value == peak]
    return best[0] if len(best) == 1 else None


def attachments(matrix):
    """Unique positive maximum in both directions on the whole enrolled pool."""
    if not matrix:
        return {}
    targets = set(next(iter(matrix.values())))
    assert all(set(row) == targets for row in matrix.values())
    reverse = {t: unique_best({s: row[t] for s, row in matrix.items()}) for t in targets}
    out = {}
    for src, row in matrix.items():
        winner = unique_best(row)
        out[src] = winner if winner is not None and row[winner] > 0 and reverse[winner] == src else None
    return out


def predict(group):
    """The source-role to anonymous picture binding is supplied after art scoring.

    words[page][token] = opaque graphemes, or null for unresolved. No identifiers
    encode order. The input includes all candidate pages, even with no tokens.
    """
    words = group["words"]
    lex = group["lex"]
    art = group["art"]
    known = {r: {tuple(x) for x in lex[r]} for r in ROLES}
    assert all(len(v) == 1 for v in known.values()) and not known["A"] & known["B"]
    rows = [(p, t, tuple(s)) for p, ws in words.items() for t, s in ws.items() if s]
    counts = Counter(s for _, _, s in rows)
    prediction = {}
    for reader in READERS:
        arms = {}
        for role in ROLES:
            candidates = {}
            for page, token, form in rows:
                if reader != "no_image" and art[role] != page:
                    continue
                if reader in ("combined", "no_image"):
                    if form not in known[role]:
                        continue
                    value = 1
                elif reader == "shape":
                    distance = min(abs(len(form) - len(f)) for f in known[role])
                    value = (-distance, counts[form] == 1, -counts[form])
                else:
                    value = counts[form]
                candidates[(page, token)] = value
            best = unique_best(candidates)
            arms[role] = list(best) if best is not None else None
        # A contradictory double choice cannot serve as a two-plate assignment.
        if all(arms.values()) and arms["A"][0] == arms["B"][0]:
            arms = dict.fromkeys(ROLES)
        prediction[reader] = arms
    return prediction


def compare(role, call, key):
    if call is None:
        return "abstain"
    page, token = call
    picture = key["picture"][role]  # unknown / absent / identified
    terms = key["terms"][page][role]  # null = unresolved, [] = established absence
    if picture["status"] == "absent" or (picture["status"] == "identified" and picture["id"] != page):
        return "wrong"
    if terms is not None and token not in terms:
        return "wrong"
    if picture["status"] == "identified" and terms is not None:
        return "correct"
    return "unknown"


def grade(groups, calls, keys):
    assert len(groups) == 7 and set(groups) == set(calls) == set(keys)
    evidence = {}
    totals = Counter()
    wrong_joint = wrong_art = 0
    for gid, group in groups.items():
        key = keys[gid]
        details = {}
        for role, pic in group["art"].items():
            truth = key["picture"][role]
            if pic is None:
                status = "abstain"
            elif truth["status"] == "unknown":
                status = "unknown"
            elif truth["status"] == "absent" or pic != truth["id"]:
                status = "wrong"
            else:
                status = "correct"
            details["art_" + role] = status
            wrong_art += status == "wrong"
        for reader in READERS:
            scored = {r: compare(r, calls[gid][reader][r], key) for r in ROLES}
            whole = all(s == "correct" for s in scored.values())
            totals[reader] += whole
            details[reader] = dict(arms=scored, whole=whole)
            if reader == "combined":
                wrong_joint += sum(s == "wrong" for s in scored.values())
            lexical = {}
            for r, call in calls[gid][reader].items():
                if call is None:
                    lexical[r] = "abstain"
                else:
                    page, token = call
                    eligible = key["terms"][page][r]
                    lexical[r] = "unknown" if eligible is None else "correct" if token in eligible else "wrong"
            details[reader]["lexical"] = lexical
        pics = key["picture"]
        evaluable = all(pics[r]["status"] == "identified" for r in ROLES)
        evaluable = evaluable and pics["A"]["id"] != pics["B"]["id"]
        details["two_identified_blocks"] = evaluable
        details["two_gradeable_qualifiers"] = bool(evaluable and all(
            key["terms"][pics[r]["id"]][r] for r in ROLES))
        if evaluable:
            # Reverse only the two physical partners; the printed words and
            # independently identified semantic categories on each plate stay fixed.
            reversed_key = dict(key, picture={"A": pics["B"], "B": pics["A"]})
            details["swapped_combined"] = {
                r: compare(r, calls[gid]["combined"][r], reversed_key) for r in ROLES}
            details["swapped_art_correct"] = sum(group["art"][r] == reversed_key["picture"][r]["id"] for r in ROLES)
            details["actual_art_correct"] = sum(details["art_" + r] == "correct" for r in ROLES)
        evidence[gid] = details
    advance = (totals["combined"] >= 5 and wrong_joint == wrong_art == 0
               and totals["combined"] > max(totals[r] for r in READERS if r != "combined"))
    return dict(groups=evidence, whole=dict(totals), wrong_joint=wrong_joint, wrong_art=wrong_art, advance=advance)


def save_first(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, sort_keys=True, separators=(",", ":"))
        f.write("\n")
