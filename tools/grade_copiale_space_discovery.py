"""Replay the first discovery calls against a case-sensitive documentary key.

The public report contains counts and commitments, never the private bridge.
Run from the repository root with the custodian's original seal present.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from subprocess import check_output


BASE = Path("results/preparation/20261203_copiale_space")
PREDICTIONS = Path("results/preparation/20261203_copiale_spaces/predictions.json")
KEY = Path("results/E683/v1/SOURCE/supplied_code_relation.json")
SEAL = Path("downloads/copiale_space_private_20261203/source_seal.json")
RAW = Path("data/raw/authentic_ciphers/LR080_delivery_v2/cipher_transcription/hop_0.body")
HASHES = {
    "predictions": "209365e511951f274404396bd17b2ed5c5ef34519cb0e9f88aac2b76fe217110",
    "anonymous": "a160604c9f6186f7ea409f9f3e3b0b685a927ede09ccc907065afca82c2ef88f",
    "seal": "880bbd4197fad4fcfd9092ebdbf9229dfac30b693636dbeb5746020deef62d81",
    "key": "895e16a07ac0130fae764d590aa5b5f95ba7c53a265b24a3ec3cc766e8a014a1"
}
CLASSES = ("space_only", "known_nonspace", "space_or_nonspace", "unknown")


def verified(path, label):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == HASHES[label], label
    return json.loads(raw)


def classification(values):
    if not values:
        return "unknown"
    kinds = {v["kind"] for v in values}
    if kinds == {"SPACE_OUTPUT"}:
        return "space_only"
    if kinds == {"LETTER_OR_CHUNK"}:
        return "known_nonspace"
    if kinds == {"SPACE_OUTPUT", "LETTER_OR_CHUNK"}:
        return "space_or_nonspace"
    raise ValueError("Unexpected operator in admitted inventory")


def grade():
    pred = verified(PREDICTIONS, "predictions")
    original = check_output(["git", "show", "0c9f677487:" + PREDICTIONS.as_posix()])
    assert sha256(original).hexdigest() == HASHES["predictions"]
    anonymous = verified(BASE / "anonymous.json", "anonymous")
    seal = verified(SEAL, "seal")
    key = verified(KEY, "key")
    assert pred["input_sha256"] == HASHES["anonymous"]
    codes = seal["mapping"]
    rows = {r["event"]: r for r in seal["rows"]}
    assert len(rows) == 203 and set(r["page"] for r in rows.values()) == set(range(1, 13))
    indexed = {}
    flags = {}
    with RAW.open("rb", buffering=0) as f:
        for event, r in rows.items():
            a, b = r["interval"]
            f.seek(a)
            observed = f.read(b-a)
            assert sha256(observed).hexdigest() == r["sha256"]
            assert observed.decode("utf-8").split() == r["codes"]
            assert observed == observed.lstrip(), "Check indentation provenance"
            excluded = {i for i, _, _ in r["dropped"]}
            for i, token in enumerate(r["codes"]):
                if i in excluded:
                    continue
                indexed[event, i] = codes[token]
                flags[event, i] = (r["page"], classification(key.get(token)), i == 0,
                                   r["line"] == 1 and i == 0, token.isupper(), len(token) == 1)
    reconstructed = [[indexed[event, i] for i in indices]
                     for event, indices in seal["shuffled_subspans"]]
    assert reconstructed == anonymous["lines"]
    seen_positions = [(e, i) for e, span in seal["shuffled_subspans"] for i in span]
    assert Counter(seen_positions) == Counter(indexed.keys())
    frequencies = Counter(t for span in anonymous["lines"] for t in span)
    assert len(frequencies) == 100 and sum(frequencies.values()) == 7882
    universe = set(frequencies)
    assert set(codes.values()) == universe and len(codes) == len(universe)
    # Independent lookup by permitted output value rather than the primary kind test.
    possible_spaces = {codes[c] for c in codes if any(
        v["value"] == "SPACE" for v in key.get(c, []))}
    possible_letters = {codes[c] for c in codes if any(
        v["value"] != "SPACE" for v in key.get(c, []))}
    independent = dict(zip(CLASSES, (possible_spaces - possible_letters,
                                     possible_letters - possible_spaces,
                                     possible_letters & possible_spaces,
                                     universe - possible_letters - possible_spaces), strict=True))
    paragraphs = "No paragraph labels or whitespace indentation in the enrolled cipher lines. First physical slot is an observable, not a paragraph label."
    def census(selected):
        result = {}
        for group in CLASSES:
            positions = [p for p, (_, kind, *_) in flags.items()
                         if kind == group and indexed[p] in selected]
            ids = {indexed[p] for p in positions}
            assert ids == selected & independent[group]
            assert len(positions) == sum(frequencies[t] for t in ids)
            result[group] = {
                "types": len(ids), "occurrences": len(positions),
                "pages": len({flags[p][0] for p in positions}),
                "physical_first_slot": sum(flags[p][2] for p in positions),
                "page_first_body_line_first_slot": sum(flags[p][3] for p in positions),
                "uppercase_spelled_types": len({indexed[p] for p in positions if flags[p][4]}),
                "uppercase_spelled_occurrences": sum(flags[p][4] for p in positions),
                "single_uppercase_occurrences": sum(flags[p][4] and flags[p][5] for p in positions),
                "uppercase_physical_first_slot": sum(flags[p][4] and flags[p][2] for p in positions),
            }
        return result
    by_caller = {}
    for label, declared in pred["calls"].items():
        selected = set(declared)
        assert len(selected) == len(declared) and selected <= universe
        by_caller[label] = {"selected": census(selected), "unselected": census(universe - selected)}
    for query in ("recurrence", "equal_type_and_mass"):
        assert len(pred["calls"][query]) == len(pred["calls"]["recurrence"])
        assert sum(frequencies[s] for s in pred["calls"][query]) == sum(
            frequencies[s] for s in pred["calls"]["recurrence"])
    return {
        "hashes": HASHES, "prediction_commit": "0c9f677487", "source": str(KEY.as_posix()),
        "published_relation": "Knight, Megyesi and Schaefer (2011), ACL W11-1202, section 5 and figure 6; https://aclanthology.org/W11-1202.pdf",
        "grade": "A selected type is a positive assertion. Its occurrences inherit the published type value for this diagnostic; occurrence function is unverified. Unselected emissions are coverage/recall opportunities, never credited as correct decisions.",
        "initial_caveat": paragraphs, "supplied_key_types": len(key),
        "observed": census(universe), "calls": by_caller,
        "unexposed_opportunity": json.loads((BASE / "roster.json").read_bytes())["untouched_metadata_only"],
        "sources_recounted": "Authenticated original 12-page intervals; every shuffled subspan and its position coverage replayed against the opaque input. Separate value-based classification and anonymous occurrence counts checked every cell.",
    }


if __name__ == "__main__":
    result = grade()
    output = BASE / "documentary_grade.json"
    raw = (json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode()
    if output.exists():
        assert output.read_bytes() == raw
    else:
        with output.open("xb") as f:
            f.write(raw)
    print(sha256(raw).hexdigest())
    for label, arm in [("all", result["observed"])] + [
            (label, parts["selected"]) for label, parts in result["calls"].items()]:
        print(label, [(arm[k]["types"], arm[k]["occurrences"]) for k in CLASSES])
