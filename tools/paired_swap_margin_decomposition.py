"""Reconstruct existing scores using released numeric files only."""
from collections import Counter
from hashlib import sha256
import json
from math import isclose, log
from pathlib import Path

ROOT = Path("results/preparation/phase1")
SWITCH = ROOT / "paired_grade_switch"
RIVALS = ("copy", "prefix_trigram", "prefix_unigram", "other_language")
VIEWS = ("IT", "ZL")


def read(path):
    return json.loads(path.read_bytes())


def reconstruct(a, b):
    assert a["call"] == b["call"] in ("F", "L") and a["reason"] == b["reason"] == "graded"
    assert a["events"] == b["events"] == 134
    p_loss = a["model"] - b["model"]
    cells = {}
    for i, name in enumerate(RIVALS):
        qa, qb = a["rivals"][i], b["rivals"][i]
        q_loss = qa - qb
        ma, mb = a["model"] - qa, b["model"] - qb
        assert (ma, mb) == (a["ratios"][i], b["ratios"][i])
        assert isclose(ma - mb, p_loss - q_loss, abs_tol=1e-11, rel_tol=0)
        cells[name] = dict(authentic=ma, altered=mb, q_loss=q_loss, margin_loss=p_loss-q_loss)
    worst = {}
    for side, stored in (("authentic", a), ("altered", b)):
        low = min(row[side] for row in cells.values())
        worst[side] = [name for name, row in cells.items() if row[side] == low]
        assert (low >= log(20)) == stored["pass20"]
    return dict(language=a["call"], events=134, p_loss=p_loss, margins=cells, limiting=worst,
                passes=all(row["altered"] >= log(20) for row in cells.values()))


def main():
    fitted = ROOT / "paired_key_mixture" / "forecast.json"
    assert sha256(fitted.read_bytes()).hexdigest() == fitted.with_suffix(".sha256").read_text().strip()
    original = read(fitted)
    rows = []
    for case in read(SWITCH / "prepare.json")["cases"]:
        swaps = read(SWITCH / (case["label"] + ".json"))
        assert [r["swap"] for r in swaps["rows"]] == [r["swap"] for r in case["eligible"]]
        for raw in swaps["rows"]:
            views = {v: reconstruct(original[case["handle"]][v], raw["views"][v]) for v in VIEWS}
            joint = all(d["passes"] for d in views.values()) and views["IT"]["language"] == views["ZL"]["language"]
            assert joint == raw["joint"]
            rows.append(dict(passage=case["label"], swap=raw["swap"], views=views, joint=joint))
    assert len(rows) == 52
    (SWITCH / "margin_decomposition.json").write_text(json.dumps(rows, indent=1, allow_nan=False) + "\n")
    print("pass patterns IT/ZL", Counter(tuple(r["views"][v]["passes"] for v in VIEWS) for r in rows))
    for v in VIEWS:
        failed = [r["views"][v] for r in rows if not r["joint"]]
        print(v, "non-survivor limiting rivals", Counter(tuple(d["limiting"]["altered"]) for d in failed))
        print(v, "non-survivor below threshold", {q:sum(d["margins"][q]["altered"] < log(20) for d in failed) for q in RIVALS})
    for r in rows:
        if r["joint"]:
            for v, d in r["views"].items():
                print(r["passage"], r["swap"], v, round(d["p_loss"],3), d["limiting"],
                      [(round(c["authentic"],2),round(c["q_loss"],2),round(c["altered"],2)) for c in d["margins"].values()])


if __name__ == "__main__":
    main()
