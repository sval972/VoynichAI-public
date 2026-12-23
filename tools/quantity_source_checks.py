"""Bounded documentary checks. No Voynich manuscript input or learned native labels."""
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/preparation/20261203_quantity"


def fdm():
    # Partial dispatcher on inputs actually at issue. Unspecified P07 never
    # selects a semantic action here. Normalization is deliberately shared.
    worked = {"fachys": 1, "ykal": 4, "ar": 9, "ataiin": 9, "shol": 12,
              "shory": 12, "cthres": 15, "y": 3, "kor": 3, "sholdy": 20}

    def classify(word, *, drain_first, vessel_first=False, last=False, unbound=True):
        tests = {1: word.startswith("fach"), 3: unbound and word in {"y", "kor", "ol"},
                 4: bool(re.search("^ykal|ykar", word)), 9: word in {"ar", "ataiin", "aiin", "daiin"},
                 12: bool(re.search("(ol|ory|edy)$", word)), 14: word in {"iin", "aiin", "chol"},
                 15: "cthr" in word, 17: word in {"shol", "otch"},
                 18: word.startswith("ror"), 19: word in {"olsh", "rorain"},
                 20: last and bool(re.search("(sholdy|shols)$", word))}
        # The published worked example requires raw lookup of ataiin.
        order = [1, 3, 4] + ([14, 9] if vessel_first else [9, 14]) + [12, 15, 17]
        order += ([19, 18] if drain_first else [18, 19]) + [20]
        return next((rule for rule in order if tests[rule]), None)

    for drain_first in [True, False]:
        for vessel_first in [True, False]:
            assert all(classify(w, drain_first=drain_first, vessel_first=vessel_first,
                                last=w == "sholdy") == rid for w, rid in worked.items())
    assert [classify("aiin", drain_first=False, vessel_first=b) for b in [False, True]] == [9, 14]
    assert [classify("rorain", drain_first=b) for b in [False, True]] == [18, 19]
    assert re.sub("ii|ee", lambda m: m[0][0], "ataiin") == "atain"
    return {"published_token_examples": len(worked), "both_replay": True,
            "same_raw_interior_rorain_rule": [18, 19], "same_raw_aiin_rule": [9, 14]}


def edition(path, expected):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected
    return ET.fromstring(data)


def measures(entry):
    return [" ".join("".join(field.itertext()).split()) for field in entry.iter("ms")]


def french(translation):
    receipts = json.loads((OUT / "web_receipts.json").read_bytes())
    source = ROOT / "literature/raw/ENTRY_AND_COLUMN_20261201"
    tc_pin = json.loads((source / "receipt.json").read_bytes())[0]["sha256"]
    tc = edition(source / "bnf_tc.xml", tc_pin)
    tl = edition(translation, receipts["tl"]["sha256"])
    left = Counter(d.get("id") for d in tc)
    right = Counter(d.get("id") for d in tl)
    ref = {d.get("id"): measures(d) for d in tl if right[d.get("id")] == 1}
    rows = []
    all_fields = Counter()
    for d in tc:
        key = d.get("id")
        fields = measures(d)
        all_fields.update(fields)
        for i, form in enumerate(fields):
            if not re.fullmatch(r"demye? (lb|once|℥)", form):
                continue
            grade = None
            if key and left[key] == 1 and key in ref and len(fields) == len(ref[key]):
                grade = ref[key][i]
                assert re.fullmatch(r"half (an? )?(lb|ounce|℥)", grade, re.I)
            rows.append({"entry": key, "measure_ordinal": i + 1, "tc": form, "tl": grade})
    # An explicit disjoint set of interspersed integer quantities in BOTH versions.
    def integers(root):
        entry, = [d for d in root if d.get("id") == "p002v_2"]
        return re.findall(r"\b(\d+)\s*(℥|\|ʒ\|)", " ".join("".join(entry.itertext()).split()))
    controls = integers(tc)
    assert controls == integers(tl) == [("26", "℥"), ("12", "℥"), ("3", "|ʒ|"),
                                       ("12", "℥"), ("6", "℥")]
    # A modifier call requires the discovered post-unit shape correspondence.
    # Independent editorial grade is separate. Prefix words/numbers, and
    # terminal unit signs alone, cannot meet this release condition.
    # The adapter certifies only these documentary correspondences. Other
    # components are distinct opaque identities without a source-side key.
    unit_handles = {"℥": 41, "ʒ": 23}
    modifier_handles = {"ß": 64, "dj": 78}
    source_members = set(unit_handles.values())
    half_endings = set(modifier_handles.values())

    def blind_release(handles):
        if len(handles) == 2 and handles[0] in source_members and handles[1] in half_endings:
            return "half"
        return "abstain"

    local_handles = {}

    def encode(field):
        out = []
        for w in field.split():
            if w not in local_handles:
                local_handles[w] = 500 + len(local_handles)
            out.append(unit_handles.get(w, modifier_handles.get(w, local_handles[w])))
        return tuple(out)

    assert blind_release((41, 64)) == "half" and blind_release((64, 41)) == "abstain"
    assert all(blind_release(encode(r["tc"])) == "abstain" for r in rows)
    assert all(blind_release(encode(n + " " + unit)) == "abstain" for n, unit in controls)
    return {"all_measure_fields": sum(all_fields.values()), "rows": rows,
            "explicit_integer_comparators": controls, "separate_measure_fields":
            {s: all_fields[s] for s in ["℥", "ʒ", "|ʒ|", "moictie"]},
            "matched_half": sum(r["tl"] is not None for r in rows),
            "correct_half_calls": 0, "wrong_half_calls": 0}


def trinity():
    # Arbitrary labels at catalogue-level boundaries, no letters in the reader.
    units = (17, 41, 23, 89, 61)
    whole, half_a, half_b, bare = 103, 64, 78, None
    examples = [(u, s, is_half) for u in units for s, is_half in
                [(bare if u == 41 else whole, False), (half_a, True), (half_b, True)]]
    correct = errors = unknown = majority_errors = 0
    for base, suffix, gold in examples:
        fit = [(u,s,h) for u,s,h in examples if u != base]
        learned = {s for _,s,h in fit if h and len({u for u,t,b in fit if b and t == s}) >= 2}
        seen_wholes = {s for _,s,h in fit if not h}
        call = True if suffix in learned else False if suffix in seen_wholes else None
        unknown += call is None
        if call is not None:
            correct += call == gold
            errors += call != gold
        majority_errors += not gold
    assert (correct, errors, unknown, majority_errors) == (14, 0, 1, 5)
    return dict(units=5, alternatives_per_unit=2, cases=15, correct=correct, errors=errors,
                abstentions=unknown, majority_correct=10, majority_wrong=majority_errors)


if __name__ == "__main__":
    run = {"franke": fdm(), "trinity": trinity(), "french": french(Path(sys.argv[1]))}
    print(json.dumps(run, indent=2, ensure_ascii=True))
