"""Compare sealed E2387 r02 JSON artifacts. This tool does not open corpus records."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json


BASE = Path("results/E2387")
REPLAY = BASE / "audit_r02" / "replay.json"
EVENTS = BASE / "producer_r02" / "events.json"
RESULT = BASE / "producer_r02" / "results.json"
RECEIPT = BASE / "audit_r02" / "comparison.json"


def compare():
    def sign(label):
        return label or "literal"

    checks = Counter()
    mismatches = []

    def same(test, context, observed, expected):
        checks[test] += 1
        if observed != expected:
            mismatches.append(f"{test} at {context}")

    blobs = {str(p.as_posix()): p.read_bytes() for p in (REPLAY, EVENTS, RESULT)}
    replay, events, results = (json.loads(b) for b in blobs.values())
    same("panel roster", "events", events.keys(), replay["support"].keys())
    same("panel roster", "ranks", results.keys(), replay["ranks"].keys())
    for panel, rows in events.items():
        supports = replay["support"][panel]
        equivalent = replay["identical_wrong_openings"][panel]
        same("junction roster", panel, rows.keys(), supports.keys())
        for loc, item in rows.items():
            real, foils = supports[loc]
            same("actual two sheet supports", (panel,loc), item["actual"], real)
            same("foil roster", (panel,loc), item["wrong"].keys(), foils.keys())
            for n, values in item["wrong"].items():
                same("foil two sheet supports", (panel,loc,n), values, foils[n])
            same("identical physical openings", (panel,loc),
                 sorted(int(n) for n in item["equivalent"]), sorted(equivalent[loc]))

    stat_names = dict(added="incremental", bearing="bearing", bearing_recovered="bearing_recoveries",
                      both="both", deletable="removable", literal="literal", recovered="union", total="total")
    for subset, independent in replay["bounds"].items():
        partition, witness, which = subset.split("/")
        if which == "joint":
            calculated = results[f"{partition}/joint"]["bounds"][witness]
        else:
            calculated = results[f"{partition}/{witness}"][which]
        same("bounds maximum", subset, calculated["maximum"], independent["maximum"])
        same("all bounds maximizers", subset, list(map(sign,calculated["all_maximizers"])),
             independent["maximizers"])
        same("bounds sign roster", subset, {sign(s) for s in calculated["by_sign"]},
             set(independent["counts"]))
        for s, row in calculated["by_sign"].items():
            same("eight bound counts", (subset,s), {stat_names[k]:v for k,v in row.items()},
                 independent["counts"][sign(s)])

    for panel, independent in replay["ranks"].items():
        result = results[panel]["specificity"]
        same("sheet denominators", panel, result["sheet_n"], independent["sheets"])
        same("selected sign", panel, sign(result["chosen"]), independent["selected"])
        same("all rank maximizers", panel, list(map(sign,result["maximizers"])), independent["maximizers"])
        same("exact maximized gain", panel, Fraction(result["joint"]), Fraction(independent["score"]))
        exact_gains = {w:{sign(s): Fraction(v) for s,v in scores.items()}
                       for w,scores in result["sign_gains"].items()}
        audit_gains = {w:{s: Fraction(v) for s,v in scores.items()}
                       for w,scores in independent["gains"].items()}
        same("every per-sign and per-witness exact gain", panel, exact_gains, audit_gains)
        histogram = {Fraction(int(k),result["denominator"]):v for k,v in result["null_histogram"].items()}
        same("exact reference histogram", panel, histogram, Counter(map(Fraction,independent["null_scores"])))
        same("reference support", panel, result["null_n"], len(independent["null_scores"]))
        same("950th of 999", panel, Fraction(result["null_95"]), Fraction(independent["q95"]))
        same("counts equal and greater-or-equal", panel, [result["null_equal"],result["null_at_or_above"]],
             [independent["eq"],independent["ge"]])
        same("fixed-sign sheet omissions", panel, result["omissions"], independent["omissions"])
        event_counts = {w:{k:stats[k] for k in ("endings","sheets")}
                        for w,stats in independent["events"].items()}
        same("nonzero contributing endings and sheets", panel, result["contributing"], event_counts)
        if panel == "validation/joint":
            same("registered primary decision", panel, result["positive"], independent["positive"])
        else:
            same("descriptive scope", panel, ("positive" in result,result["scope"]), (False,"descriptive"))
    primary = replay["ranks"]["validation/joint"]
    return dict(matches=not mismatches, mismatches=mismatches, checks=dict(checks),
                digests={path:sha256(data).hexdigest() for path,data in blobs.items()},
                primary={k:primary[k] for k in ("score","q95","eq","ge","events","selected","positive")},
                note="Single independent native replay saved before opening producer output. The producer stores a histogram; agreement was assessed at that resolution.")


if __name__ == "__main__":
    report = compare()
    blob = (json.dumps(report, sort_keys=True, indent=2)+"\n").encode("utf8")
    if RECEIPT.exists():
        if RECEIPT.read_bytes() != blob:
            raise SystemExit("Receipt already exists and differs.")
    else:
        with RECEIPT.open("xb") as out:
            out.write(blob)
    print(json.dumps(report))
    if not report["matches"]:
        raise SystemExit(1)
