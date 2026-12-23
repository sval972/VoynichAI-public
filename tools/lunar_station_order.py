"""Calibrate a circular lunar-station ordering on three external historical sources."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "literature/raw/LUNAR_MANSIONS"
FORMS = ROOT / "literature/notes/lunar_station_readings_2026-11-26.json"
RESULT = ROOT / "reports/E2371_lunar_calibration.json"
HELD = [(a-1,b-1) for a,b in ((1,4),(1,16),(3,8),(4,7),(4,11),(4,16),(5,6),
                                  (6,20),(8,11),(9,12),(11,16),(14,17))]
ANCHOR = list(combinations(range(21,25),2))
BEARINGS = [(start, direction) for start in range(28) for direction in (1,-1)]


def normalized(word):
    text = "".join(ch for ch in unicodedata.normalize("NFD", word.lower()) if ch.isalpha())
    for article in ("al", "ال"):
        if text.startswith(article):
            return text[len(article):]
    return text


def compatible_pairs(words):
    parts = [{s[i:i+2] for i in range(len(s)-1)} for s in words]
    frequency = Counter(piece for pieces in parts for piece in pieces)
    rare = [{g for g in pieces if frequency[g] <= 4} for pieces in parts]
    return [[bool(left & right) for right in rare] for left in rare]


def three_disjoint(edges):
    return any(len(set(a+b+c)) == 6 for a,b,c in combinations(edges,3))


def evaluate(graph, ring):
    rows = []
    for start, direction in BEARINGS:
        aligned = [ring[(start + direction*i) % 28] for i in range(28)]
        anchor = sum(graph[aligned[a]][aligned[b]] for a,b in ANCHOR)
        anchor += 2 * graph[aligned[25]][aligned[26]]
        held = [edge for edge in HELD if graph[aligned[edge[0]]][aligned[edge[1]]]]
        rows.append((anchor, len(held), (start, direction), held))
    top = max(row[0] for row in rows)
    pilots = [row for row in rows if row[0] == top]
    best = max(row[1] for row in pilots)
    winners = [r for r in pilots if r[1] == best]
    qualifies = top >= 5 and len(pilots) <= 2 and len(winners) == 1 and best >= 6 and three_disjoint(winners[0][3])
    return dict(anchor=top, anchor_ties=len(pilots), held=best,
                bearings=[list(row[2]) for row in winners], qualifies=qualifies)


def sources():
    s = (SOURCE/"qutayba.txt").read_text("utf-8")
    headings = re.findall(r"^### \|\| (\d+)- ([^\n]+)", s, re.M)
    if [int(i) for i,_ in headings[:28]] != list(range(1,29)):
        raise ValueError("Missing or reordered Arabic heading")
    data = {"qutayba": ([name.split(" «")[0] for _,name in headings[:28]], 0)}
    for key, row in json.loads(FORMS.read_bytes()).items():
        offset = row["station_at_first"] - 1
        forms = row["forms"]
        data[key] = (forms[-offset:] + forms[:-offset] if offset else forms, offset)
    return data


def panels(offset):
    ring = list(range(28))
    yield "true", ring[offset:] + ring[:offset]
    body = ring[:21]
    for step in range(1,21):
        yield f"shift{step}", body[step:] + body[:step] + ring[21:]
    yield "reverse", body[::-1] + ring[21:]
    for seed in range(200):
        def key(i):
            return sha256(f"E2371|{seed}|{i}".encode()).digest()
        yield f"random{seed}", sorted(body,key=key) + ring[21:]


def main():
    results = {}
    for name,(raw,offset) in sources().items():
        words = [normalized(w) for w in raw]
        graph = compatible_pairs(words)
        if name == "qutayba" and [p for p in combinations(range(21),2) if graph[p[0]][p[1]]] != HELD:
            raise ValueError("Reference pairs differ from registration")
        result = {key:evaluate(graph,ring) for key,ring in panels(offset)}
        truth = result["true"]
        truth_ok = truth["qualifies"] and truth["bearings"] == [[(-offset)%28,1]]
        shifted = sum(r["qualifies"] for k,r in result.items() if k.startswith("shift") or k=="reverse")
        random = sum(r["qualifies"] for k,r in result.items() if k.startswith("random"))
        results[name] = dict(panels=result, true_recovery=truth_ok, displaced_support=shifted,
                             shuffled_support=random, passed=truth_ok and not shifted and random<=10)
        print(name, truth, "correct", truth_ok, "wrong", shifted, random)
    RESULT.write_text(json.dumps(results,sort_keys=True,indent=2)+"\n", encoding="utf-8")


if __name__=="__main__":
    main()
