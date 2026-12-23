"""Independent r02 grade replay. Image and token prediction retain the r01 rules."""

from collections import Counter

try:
    from .audit_fuchs_transfer import METHODS, ROLES, image_calls, replay_calls
except ImportError:  # Direct execution of the synthetic check.
    from audit_fuchs_transfer import METHODS, ROLES, image_calls, replay_calls


def preflight(exposure):
    """Operate on the seven exposure labels alone, before any held grade is read."""
    if len(exposure) != 7 or any(e not in {"clean", "exposed", "uncertified"} for e in exposure.values()):
        raise ValueError("seven independently classified groups required")
    counts = Counter(exposure.values())
    return {"clean": counts["clean"], "exposed": counts["exposed"],
            "uncertified": counts["uncertified"], "score_permitted": counts["clean"] >= 5}


def _validate(key):
    pictures, roster = key["picture"], set(key["terms"])
    for role, opposite in (("A", "B"), ("B", "A")):
        p = pictures[role]
        ex = p["excluded"]
        if not isinstance(ex, list) or len(set(ex)) != len(ex) or not set(ex) <= roster:
            raise ValueError("bad excluded-page roster")
        single = p["single_cut_pages"]
        if type(single) is not list or len(set(single)) != len(single) or not set(single) <= roster:
            raise ValueError("invalid roster of single-cut impressions")
        opposite_single = pictures[opposite]["single_cut_pages"]
        if set(single).intersection(ex) or set(single).intersection(opposite_single):
            raise ValueError("contradictory evidence on a single-cut impression")
        status = p["status"]
        if status not in {"identified", "absent", "unknown"}:
            raise ValueError("unsupported picture grade")
        unique = p.get("single_unique", False)
        if type(unique) is not bool or (unique and status != "identified"):
            raise ValueError("single-cut certificate must refer to an identified page")
        if status == "absent" and single:
            raise ValueError("an absent block has a certified impression")
        if status == "identified":
            if p["id"] not in roster or p["id"] in ex or p["id"] in opposite_single:
                raise ValueError("identified page missing or explicitly excluded")
            if unique and set(single) != {p["id"]}:
                raise ValueError("a sole impression must agree with the single-cut roster")
            if unique and pictures[opposite].get("id") == p["id"] and pictures[opposite]["status"] == "identified":
                raise ValueError("opposite roles conflict with certified single ownership")
        elif p.get("id") is not None:
            raise ValueError("an unresolved or absent partner cannot have an identified id")


def art_status(role, page, pictures):
    if page is None:
        return "abstain"
    own = pictures[role]
    other = pictures["B" if role == "A" else "A"]
    if own["status"] == "absent" or page in own["excluded"] or page in other["single_cut_pages"]:
        return "wrong"
    if own["status"] == "identified" and own["id"] == page:
        return "correct"
    if own["status"] == "identified" and own.get("single_unique") is True:
        return "wrong"
    if other["status"] == "identified" and other.get("single_unique") is True and other["id"] == page:
        return "wrong"
    return "unknown"


def _parts(role, pair, key):
    if pair is None:
        return "abstain", "abstain"
    page, token = pair
    options = key["terms"][page][role]
    word = "unknown" if options is None else "correct" if token in options else "wrong"
    art = art_status(role, page, key["picture"])
    if "wrong" in (art, word):
        return "wrong", word
    return ("correct" if art == word == "correct" else "unknown"), word


def replay_grade(readings, keys):
    """Score optional credits and mandatory errors on the fixed seven groups.

    Per-arm combined status incorporates an art-only error. Raw token-call and
    lexical component errors are retained separately. On a failed preflight
    the result has neither scores nor an advancement decision.
    """
    exposure = {gid: key["exposure"] for gid, key in keys.items()}
    gate = preflight(exposure)
    if not gate["score_permitted"]:
        return {"status": "insufficient_clean", "exposure": gate, "advance": None}
    if set(readings) != set(keys):
        raise ValueError("enrollment and predictions differ")
    whole = dict.fromkeys(METHODS, 0)
    coverage, groups = Counter(), {}
    arm_counts = {method: Counter() for method in METHODS}
    for gid, key in keys.items():
        _validate(key)
        record = readings[gid]
        if any(page is not None and page not in key["terms"] for page in record["art"].values()):
            raise ValueError("image release outside frozen page roster")
        calls = record["calls"]
        pictures = key["picture"]
        clean = exposure[gid] == "clean"
        art = {r: art_status(r, record["art"][r], pictures) for r in ROLES}
        coverage["wrong_art"] += list(art.values()).count("wrong")
        result = {"exposure": exposure[gid], "art_A": art["A"], "art_B": art["B"]}
        for method in METHODS:
            arms, lexical, raw = {}, {}, {}
            for r in ROLES:
                token_call = calls[method][r]
                if method != "no_image" and token_call is not None and token_call[0] != record["art"][r]:
                    raise ValueError("image-based token call differs from its image release")
                status, word = _parts(r, token_call, key)
                raw[r], lexical[r] = status, word
                if method == "combined":
                    coverage["wrong_released_token_call"] += status == "wrong"
                    coverage["wrong_lexical_component"] += word == "wrong"
                    coverage["wrong_lexical_only"] += word == "wrong" and art[r] != "wrong"
                    if art[r] == "wrong":
                        status = "wrong"
                arms[r] = status
            arm_counts[method].update(arms.values())
            raw_whole = all(s == "correct" for s in arms.values())
            credited = clean and raw_whole
            whole[method] += credited
            result[method] = {
                "arms": arms, "lexical": lexical, "word_call_joint": raw,
                "raw_whole": raw_whole, "whole": credited,
            }
        coverage["one_correct_joint_arm"] += list(result["combined"]["arms"].values()).count("correct") == 1
        for r in ROLES:
            p = pictures[r]
            coverage["picture_" + p["status"]] += 1
            if p["status"] == "identified":
                terms = key["terms"][p["id"]][r]
                label = "unknown" if terms is None else "present" if terms else "absent"
                coverage["term_on_identified_block_" + label] += 1
        named = all(pictures[r]["status"] == "identified" for r in ROLES)
        distinct = named and pictures["A"]["id"] != pictures["B"]["id"]
        slots = distinct and all(key["terms"][pictures[r]["id"]][r] for r in ROLES)
        result.update(two_identified_blocks=distinct, two_gradeable_qualifiers=bool(slots))
        coverage["two_identified_blocks"] += distinct
        coverage["two_gradeable_qualifiers"] += bool(slots)
        if distinct:
            # Reverse the hypothetical ownership grades, holding the actual
            # physical page/token grades and predictions fixed for both roles.
            reversed_pic = {"A": pictures["B"], "B": pictures["A"]}
            swapped = {"picture": reversed_pic, "terms": key["terms"]}
            swap_art = {r: art_status(r, record["art"][r], reversed_pic) for r in ROLES}
            swap_raw = {r: _parts(r, calls["combined"][r], swapped)[0] for r in ROLES}
            swap_joint = {r: "wrong" if swap_art[r] == "wrong" else swap_raw[r] for r in ROLES}
            result.update(swapped_combined=swap_joint, swapped_art=swap_art)
            for label, a, b in (("art", art, swap_art), ("joint", result["combined"]["arms"], swap_joint)):
                delta = list(a.values()).count("correct") - list(b.values()).count("correct")
                coverage[f"{label}_hits_" + ("actual" if delta > 0 else "swapped" if delta < 0 else "tie")] += 1
        groups[gid] = result
    wrong = arm_counts["combined"]["wrong"]
    tests = {
        "five_full": whole["combined"] >= 5, "no_wrong_release": wrong == 0,
        "strict_gain": all(whole["combined"] > whole[m] for m in METHODS if m != "combined"),
    }
    return {
        "status": "graded", "exposure": gate, "whole": whole, "groups": groups,
        "wrong_art": coverage["wrong_art"], "wrong_joint": wrong,
        "wrong_released_token_call": coverage["wrong_released_token_call"],
        "wrong_lexical_component": coverage["wrong_lexical_component"],
        "wrong_lexical_only": coverage["wrong_lexical_only"],
        "coverage": dict(coverage), "arm_counts": arm_counts, "conditions": tests,
        "advance": all(tests.values()),
    }


def synthetic():
    from copy import deepcopy

    # Recompute opaque image and token calls; the third plate repeats both
    # discovery forms. Another form on each true plate wins the shape rival.
    words = {
        "t": {"e": ["1", "2"], "h": ["z", "q"], "v": ["d", "v"]},
        "s": {"f": ["3", "4"], "h": ["z", "q"], "w": ["x", "y"]},
        "w": {"c": ["1", "2"], "d": ["3", "4"], "h": ["z", "q"]},
    }
    lex = {"A": [["1", "2"]], "B": [["3", "4"]]}
    matrix = {"n": {"t": 4, "s": 3, "w": 2}, "m": {"t": 1, "s": 4, "w": 2}}
    role = {"A": "n", "B": "m"}
    base = replay_calls(matrix, role, words, lex)
    truths = {
        "exposure": "clean", "picture": {
            "A": {"status": "identified", "id": "t", "excluded": ["s"], "single_unique": True,
                  "single_cut_pages": ["t"]},
            "B": {"status": "identified", "id": "s", "excluded": ["t"], "single_unique": True,
                  "single_cut_pages": ["s"]},
        },
        "terms": {"t": {"A": ["e"], "B": []}, "s": {"A": [], "B": ["f"]}, "w": {"A": ["c"], "B": ["d"]}},
    }
    all_base = {g: deepcopy(base) for g in range(7)}
    all_keys = {g: deepcopy(truths) for g in range(7)}
    all_keys[5]["exposure"] = "exposed"
    all_keys[6]["exposure"] = "uncertified"
    clean = replay_grade(all_base, all_keys)
    assert clean["advance"] and clean["whole"]["combined"] == 5
    assert clean["groups"][5]["combined"]["raw_whole"] and not clean["groups"][5]["combined"]["whole"]
    assert clean["exposure"] == {"clean": 5, "exposed": 1, "uncertified": 1, "score_permitted": True}

    for focus, opposite in (("A", "B"), ("B", "A")):
        for abstain in (False, True):
            keys = deepcopy(all_keys)
            obs = deepcopy(all_base)
            p = keys[5]["picture"]
            p[focus] = {"status": "unknown", "excluded": [], "single_unique": False, "single_cut_pages": []}
            # Predict the certified single-cut page belonging to the opposite
            # role. It may also carry a plausible word for the focal role.
            page = p[opposite]["id"]
            keys[5]["terms"][page][focus] = ["j"]
            obs[5]["art"] = {focus: page, opposite: None}
            for m in METHODS:
                obs[5]["calls"][m] = {focus: None if abstain else [page, "j"], opposite: None}
            result = replay_grade(obs, keys)
            assert result["conditions"] == {"five_full": True, "no_wrong_release": False, "strict_gain": True}
            assert result["wrong_joint"] == result["wrong_art"] == 1
            assert result["wrong_released_token_call"] == int(not abstain)
            assert result["wrong_lexical_component"] == 0
            # In a multiple-cut or repeated impression the opposite owner's
            # identification alone no longer excludes the focal ownership.
            p[opposite]["single_unique"] = False
            p[opposite]["single_cut_pages"] = []
            duplicate = replay_grade(obs, keys)
            assert duplicate["wrong_joint"] == 0 and duplicate["groups"][5]["art_" + focus] == "unknown"
            p[focus]["excluded"] = [page]
            explicit = replay_grade(obs, keys)
            assert explicit["wrong_joint"] == 1 and not explicit["advance"]
            # Independently false word AND false picture count only once.
            obs[5]["calls"]["combined"][focus] = [page, "not_eligible"]
            both = replay_grade(obs, keys)
            assert both["wrong_joint"] == both["wrong_lexical_component"] == 1
            assert both["wrong_lexical_only"] == 0
            # Independently located duplicates identify two single-cut pages
            # for one role, although neither is a globally unique impression.
            p[focus]["excluded"] = []
            p[opposite]["single_cut_pages"] = [page, "w"]
            assert art_status(focus, "w", p) == "wrong"
            assert art_status(opposite, "w", p) == "unknown"
            assert replay_grade(obs, keys)["wrong_art"] == 1
    duplicate_key = deepcopy(all_keys)
    pictures = duplicate_key[0]["picture"]
    pictures["B"].update(single_unique=False, single_cut_pages=["s", "w"], excluded=[])
    pictures["A"].update(single_unique=False, single_cut_pages=[], excluded=[])
    switched = deepcopy(all_base)
    switched[0]["art"]["A"] = "w"
    for method in METHODS:
        switched[0]["calls"][method]["A"] = None
    reversal = replay_grade(switched, duplicate_key)["groups"][0]
    assert reversal["art_A"] == "wrong" and reversal["swapped_art"]["A"] == "unknown"
    assert reversal["combined"]["arms"]["A"] == "wrong"
    assert reversal["swapped_combined"]["A"] == "abstain"
    tied = deepcopy(all_base)
    for group in tied.values():
        group["calls"]["shape"] = deepcopy(group["calls"]["combined"])
    tie = replay_grade(tied, all_keys)
    assert tie["whole"]["shape"] == tie["whole"]["combined"] == 5 and not tie["advance"]
    minimal = {i: {"exposure": "clean" if i < 4 else "uncertified"} for i in range(7)}
    early = replay_grade(None, minimal)
    assert early["status"] == "insufficient_clean" and early["advance"] is None and "whole" not in early
    print("Synthetic r02 replay passed reciprocal exclusions, abstentions, duplicates and exposure gates.")


if __name__ == "__main__":
    synthetic()
