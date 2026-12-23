"""E2399 r02 diplomatic encoding and finite grading. Prediction remains at r01."""
from collections import Counter
import unicodedata

from tools.fuchs_transfer import READERS, ROLES
from tools.fuchs_transfer_encode import DISCOVERY, encode, pieces


def units(word):
    result = []
    for unit in pieces(word):
        if unicodedata.combining(unit[0]):
            raise ValueError("unattached mark needs an uncertain reading")
        if unit[0].isalpha():
            unit = unit[0] + "".join("\u0304" if c in "\u0303\u0304\u0305" else c for c in unit[1:])
        result.append(unit)
    return tuple(result)


def written(token):
    if token["uncertainty"] or token["written"] is None:
        return None
    value = pieces(token["written"])
    if any(unicodedata.combining(piece[0]) for piece in value):
        return None
    return units(token["written"])


def print_agreement(first, second):
    if first["boundary_uncertain"] or second["boundary_uncertain"]:
        return None
    a, b = first["tokens"], second["tokens"]
    if len(a) != len(b):
        return None
    return [written(x) if written(x) == written(y) else None for x, y in zip(a, b)]


def view(key, pages):
    if len(key) < 32:
        raise ValueError("fresh local secret required")
    def signs(word):
        return [encode(key, "sign", c) for c in word] if word else None
    words = {}
    for page, reading in pages.items():
        words[encode(key, "page", page)] = dict(sorted(
            (encode(key, "token", page + "|" + str(i)), signs(written(t)) if not reading["boundary_uncertain"] else None)
            for i, t in enumerate(reading["tokens"], 1)))
    return {"lex": {r: [signs(units(w))] for r, w in DISCOVERY.items()}, "words": dict(sorted(words.items()))}


def exposure_gate(labels):
    if len(labels) != 7 or set(labels.values()) - {"clean", "exposed", "uncertified"}:
        raise ValueError("seven source-certified exposure decisions required")
    return sum(value == "clean" for value in labels.values()) >= 5


def exclusions(pictures, pages):
    """Distinguish independently excluded pages from unresolved ownership."""
    out = {}
    for role, other_role in (("A", "B"), ("B", "A")):
        p, other = pictures[role], pictures[other_role]
        ex = p["excluded"]
        if type(ex) is not list or len(set(ex)) != len(ex) or set(ex) - pages:
            raise ValueError("invalid exclusion roster")
        singles = p["single_cut_pages"]
        if type(singles) is not list or len(set(singles)) != len(singles) or set(singles) - pages:
            raise ValueError("invalid single-cut ownership roster")
        if set(ex) & set(singles) or set(singles) & set(other["single_cut_pages"]):
            raise ValueError("contradictory ownership of a single-cut page")
        wrong = set(ex)
        status = p["status"]
        if status not in {"identified", "unknown", "absent"}:
            raise ValueError("invalid picture state")
        if type(p["single_unique"]) is not bool or p["single_unique"] and status != "identified":
            raise ValueError("single ownership requires evidence")
        if status == "identified" and p["id"] not in pages or status != "identified" and p.get("id") is not None:
            raise ValueError("invalid picture identity")
        if status == "absent":
            if singles:
                raise ValueError("absent role has an identified impression")
            wrong.update(pages)
        if p["single_unique"]:
            if set(singles) != {p["id"]}:
                raise ValueError("sole single-cut ownership must match page evidence")
            wrong.update(pages - {p["id"]})
        wrong.update(other["single_cut_pages"])
        if other["single_unique"]:
            wrong.add(other["id"])
        if status == "identified" and p["id"] in wrong:
            raise ValueError("inconsistent ownership evidence")
        out[role] = wrong
    return out


def assess(key, record):
    pictures, terms = key["picture"], key["terms"]
    wrong = exclusions(pictures, set(terms))
    def art(role, page):
        if page is None:
            return "abstain"
        if page not in terms:
            raise ValueError("page outside frozen roster")
        if page in wrong[role]:
            return "wrong"
        return "correct" if pictures[role].get("id") == page else "unknown"
    actual = {r: art(r, record["art"][r]) for r in ROLES}
    methods = {}
    for method in READERS:
        arm, lex, raw = {}, {}, {}
        for role in ROLES:
            call = record["calls"][method][role]
            verdict = word = "abstain"
            if call is not None:
                page, token = call
                if method != "no_image" and page != record["art"][role]:
                    raise ValueError("token call outside released picture")
                allowed = terms[page][role]
                word = "unknown" if allowed is None else "correct" if token in allowed else "wrong"
                image = art(role, page)
                verdict = "wrong" if "wrong" in (image, word) else "correct" if image == word == "correct" else "unknown"
            raw[role], lex[role] = verdict, word
            arm[role] = "wrong" if method == "combined" and actual[role] == "wrong" else verdict
        methods[method] = {"arms": arm, "lexical": lex, "word_call_joint": raw,
                           "whole": key["exposure"] == "clean" and all(v == "correct" for v in arm.values())}
    return actual, methods


def grade(readings, keys):
    if not exposure_gate({g: k["exposure"] for g, k in keys.items()}):
        return {"status": "insufficient_clean", "advance": None}
    if set(readings) != set(keys):
        raise ValueError("mismatched enrolled groups")
    results, whole = {}, Counter({m: 0 for m in READERS})
    wrong_joint = wrong_art = 0
    for g, key in keys.items():
        art, methods = assess(key, readings[g])
        for m in READERS:
            whole[m] += methods[m]["whole"]
        wrong_art += sum(v == "wrong" for v in art.values())
        wrong_joint += sum(v == "wrong" for v in methods["combined"]["arms"].values())
        result = dict(exposure=key["exposure"], art=art, methods=methods)
        a, b = (key["picture"][r] for r in ROLES)
        if a["status"] == b["status"] == "identified" and a["id"] != b["id"]:
            swapped = dict(key, picture={"A": b, "B": a})
            swap_art, swap_methods = assess(swapped, readings[g])
            result.update(swapped_art=swap_art, swapped_joint=swap_methods["combined"]["arms"],
                          two_gradeable_qualifiers=all(key["terms"][p["id"]][r] for r, p in zip(ROLES, (a, b))))
        results[g] = result
    advance = whole["combined"] >= 5 and wrong_joint == 0 and whole["combined"] > max(whole[m] for m in READERS if m != "combined")
    return dict(status="graded", groups=results, whole=dict(whole), wrong_joint=wrong_joint, wrong_art=wrong_art, advance=advance)
