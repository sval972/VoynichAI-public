"""Read back new outputs with separate case, control and interval calculations."""
from hashlib import sha256
from itertools import product
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2213 as run


def verify(directory, physical=False, full_rows=False):
    panels = []
    receipts = []
    for phase in ("producer", "auditor"):
        receipt = run.load(directory + f"/{phase}_complete.json")
        assert receipt["status"] == ("COMPLETE" if phase == "producer" else "AUDIT_PASS")
        assert all(run.digest(path) == expected for path, expected in receipt["outputs"].items())
        panels.append(run.load(directory + f"/{phase}_panel.json"))
        receipts.append(receipt)
    assert panels[0] == panels[1] and receipts[0]["freeze"] == receipts[1]["freeze"]
    panel = panels[0]
    projected = panel["selection_projection"]
    assert projected["protected_access"] is False
    assert projected["source_role"] == "DERIVED_E2208_ALL_TRAIN_FRAMES"
    palettes = run.load(run.PALETTE)["palettes"]
    units = set(palettes["ZL"]) | set(palettes["IT"])
    lookups, cases = {}, {}
    for view in run.VIEWS:
        rows = projected["views"][view]["frames"]
        lookups[view] = {row["locus"]: row for row in rows}
        assert len(lookups[view]) == len(rows)
        ledger = projected["views"][view]["ledger"]["f105"]
        assert len(ledger["word_rows"]) == len(ledger["unit_donors"])
        cases[view] = {}
        for row, donor in zip(ledger["word_rows"], ledger["unit_donors"], strict=True):
            page, locus, index, word, unfamiliar, final = row[:6]
            source = lookups[view][locus]
            assert source["page"] == page == "f105v" and source["group"] == "f105"
            offsets = dict(zip(source["source_word_indices"], source["text"].split(" "), strict=True))
            assert offsets[index] == word
            if unfamiliar and not final and donor is None:
                cases[view][locus, index, word] = source
        assert len(cases[view]) == panel["source_candidate_counts"][view]
    common = [key for key in cases["ZL_EVA"] if key in cases["IT_EVA"]]
    common.sort(key=lambda key: (cases["ZL_EVA"][key]["start"], key[0], key[1], key[2]))
    assert len(common) == panel["common_candidates"] == len(panel["targets"])
    for number, (key, target) in enumerate(zip(common, panel["targets"], strict=True), 1):
        locus, index, word = key
        assert (target["locus"], target["source_word_index"], target["word"]) == key
        assert target["id"] == f"T{number}"
        windows = []
        for view in run.VIEWS:
            source = cases[view][key]
            words = source["text"].split(" ")
            position = source["source_word_indices"].index(index)
            if full_rows:
                lo, hi = 0, len(words)
            else:
                lo, hi = max(0, position-2), min(len(words), position+3)
            windows.append(dict(words=words[lo:hi], indices=source["source_word_indices"][lo:hi],
                                position=position-lo))
            assert panel["lines"][locus][view] == source
        if windows[0] != windows[1]:
            assert target["status"] == "CONTEXT_DISAGREEMENT"
            continue
        window = windows[0]
        assert target["context"] == window
        words, position = window["words"], window["position"]
        if position in (0, len(words)-1):
            assert target["status"] == "MISSING_FLANK"
            continue
        left = len("".join(words[:position]))
        right = len("".join(words[:position+1]))
        assert (target["left"], target["right"]) == (left, right)
        boundary = [len("".join(words[:i])) for i in range(1, len(words))]
        internal = []
        for wi, spelling in enumerate(words):
            start_offset = len("".join(words[:wi]))
            for cut in range(1, len(spelling)):
                crossing = any(spelling.startswith(unit, start) and start < cut < start+len(unit)
                               for unit in units for start in range(len(spelling)))
                if not crossing:
                    internal.append(start_offset+cut)
        ordering = lambda cut: (abs(2*cut-left-right), cut)
        spaces = sorted(set(boundary)-{left, right}, key=ordering)[:2]
        internals = sorted(internal, key=ordering)[:2]
        assert target["space_controls"] == spaces and target["within_controls"] == internals
        assert target["tape"] == "".join(words)
        assert target["status"] == ("READY" if len(spaces) == len(internals) == 2 else "MISSING_CONTROLS")
    assert panel["outcome"] == ("PANEL_READY" if len(common) == 3 and
                               any(target["status"] == "READY" for target in panel["targets"])
                               else "UNASSESSABLE_SELECTION")
    outcome = panel["outcome"]
    measured = 0
    if physical:
        observations = run.load(directory+"/physical/observations.json")
        result = run.load(directory+"/physical/measurement_result.json")
        assert run.digest(directory+"/physical/observations.json") == result["observations_sha256"]
        source = run.load(directory+"/source_received.json")
        assert observations["source_sha256"] == result["source_sha256"] == source["sha256"]
        statuses = []
        for target, saved in zip(panel["targets"], result["cases"], strict=True):
            intervals = {}
            raw = observations["targets"][target["id"]]
            for kind in ("left", "right", "space1", "space2", "within1", "within2"):
                item = raw[kind]
                if item["status"] != "MEASURED":
                    intervals[kind] = None
                    continue
                left, right = item["left_right_edge"], item["right_left_edge"]
                choices = [max(0, b-a-1) for a, b in product(
                    range(left[0], left[1]+1), range(right[0], right[1]+1))]
                intervals[kind] = [min(choices), max(choices)]
                measured += 1
                receipt = run.load(directory+f'/physical/strip_{item["strip_number"]:02d}_receipt.json')
                assert receipt["locus"] == target["locus"] and receipt["source_sha256"] == source["sha256"]
                assert run.digest(receipt["path"]) == receipt["sha256"]
                assert receipt["box"][1] <= item["row_band"][0] < item["row_band"][1] <= receipt["box"][3]
            assert saved["intervals"] == intervals
            if target["status"] != "READY" or any(value is None for value in intervals.values()):
                expected = "UNASSESSABLE_ITEM"
            else:
                spaces = [intervals["space1"], intervals["space2"]]
                insides = [intervals["within1"], intervals["within2"]]
                cl = sum(x[0] for x in spaces)
                ch = sum(x[1] for x in spaces)
                il = sum(x[0] for x in insides)
                ih = sum(x[1] for x in insides)
                ends = []
                for kind in ("left", "right"):
                    gap = intervals[kind]
                    ends.append("UNSEPARATED_CONTROLS" if cl-ih < 6
                                else "SPACE_LIKE" if 8*gap[0] >= ih+3*ch
                                else "WITHIN_WORD_LIKE" if 8*gap[1] <= 3*il+cl
                                else "OVERLAP_OR_OPEN")
                assert saved["ends"] == ends
                expected = ("BOTH_SPACE_LIKE" if ends == ["SPACE_LIKE"]*2
                            else "HAS_WITHIN_WORD_LIKE" if "WITHIN_WORD_LIKE" in ends
                            else "OPEN_BOUNDARIES")
            assert saved["status"] == expected
            statuses.append(expected)
        expected = ("OBSERVED_DELIMITED_COUNTEREXAMPLE" if "BOTH_SPACE_LIKE" in statuses
                    else "ALL_SELECTED_HAVE_CLOSE_SEAM" if statuses and
                    all(s == "HAS_WITHIN_WORD_LIKE" for s in statuses)
                    else "UNASSESSABLE_PHYSICAL_PANEL" if
                    all(s == "UNASSESSABLE_ITEM" for s in statuses)
                    else "OPEN_OR_MIXED_BOUNDARIES")
        assert result["outcome"] == expected
        outcome = expected
    proof = dict(status="PASS", outcome=outcome, cases=len(common),
                 selected_derived_frame_reads=sum(len(rows) for rows in lookups.values()),
                 original_input_archive_reads=0, protected_payload_reads=0,
                 measured_gaps_rebuilt=measured, independent_physical_annotation=False)
    run.save(directory+("/physical_verification.json" if physical else "/selection_verification.json"), proof)
    print(json.dumps(proof))


if __name__ == "__main__":
    verify(sys.argv[1], "--physical" in sys.argv)
