"""Frozen paired-edge diagnostic. This module reads no Voynich text."""
from collections import Counter
from functools import lru_cache
import json
from math import factorial, prod
from pathlib import Path
import unicodedata

from tools.f58_echo_opportunity import near_perfect_count
from tools.plant_card_metadata import ROOT


def injection(left, right):
    if len(left) != len(right):
        raise ValueError("Unequal aligned columns")
    if len(set(left)) < len(set(right)):
        left, right = right, left
    col = {v:i for i,v in enumerate(sorted(set(right)))}
    weights = {v:Counter() for v in left}
    for a,b in zip(left,right):
        weights[a][col[b]] += 1
    rows = list(weights.values())

    @lru_cache(None)
    def visit(i, used):
        if i == len(rows):
            return 0
        best = visit(i+1, used)
        for j, weight in rows[i].items():
            if not used & (1 << j):
                best = max(best, weight + visit(i+1, used | (1 << j)))
        return best
    return visit(0, 0)


def score(left, right):
    pairs = [(a,b) for a,b in zip(left,right,strict=True) if a is not None and b is not None]
    if not pairs:
        raise ValueError("Empty panel")
    lhs, rhs = zip(*pairs)
    first = {}
    hits = 0
    for a,b in pairs:
        if a in first:
            hits += first[a] == b
        else:
            first[a] = b
    n, repeats = len(pairs), len(pairs)-len(first)
    m = injection(lhs, rhs)
    lc, rc = tuple(Counter(lhs).values()),tuple(Counter(rhs).values())
    denominator = factorial(n)//prod(factorial(v) for v in rc)
    missed = repeats-hits
    numerator = near_perfect_count(lc, rc, missed) if missed <= 1 else None
    qualifies = (repeats>=5 and missed<=1 and m>=n-1 and 40*numerator<=denominator)
    return dict(n=n, repeats=repeats, hits=hits, best=m, tail=numerator, arrangements=denominator,
                qualifies=qualifies)


def directions(left, right, offset=0):
    offset %= len(right)
    moved = right[offset:] + right[:offset]
    return {"forward": score(left, moved), "reverse": score(left, moved[::-1])}


def dante(section, canto, low, high):
    path = ROOT / "data/raw/campaign_known_inputs/divina_commedia.txt"
    from hashlib import sha256
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != "aafa15bbc0644dac7680ce3d0e4494b99775fbc83394cb7ad88145a0f8d6b31e":
        raise ValueError("Changed Dante source")
    lines = [line.strip() for line in raw.decode("utf-8-sig").splitlines()]
    starts = [i+2 for i,s in enumerate(lines[:-1]) if s==section and lines[i+1]=="Canto "+canto]
    excerpts = set()
    for start in starts:
        verses = []
        for line in lines[start:]:
            if line in ("Inferno","Purgatorio","Paradiso") or line.startswith("Canto "):
                break
            if line:
                verses.append(line)
        excerpts.add(tuple(verses[low-1:high]))
    if len(excerpts) != 1:
        raise ValueError("Duplicated Dante excerpts disagree or section is missing")
    extracted = []
    for line in excerpts.pop():
        letters = [c for c in unicodedata.normalize("NFD",line).casefold() if c.isalpha()]
        if not letters:
            raise ValueError("Unexpected nonverse line")
        extracted.append((letters[0],letters[-1]))
    if len(extracted)!=high-low+1:
        raise ValueError("Verse range changed")
    # All Dante sources are normalized the same way as the known Latin alphabets.
    return tuple("".join(side).upper().replace("V","U") for side in zip(*extracted))


def renamed(values, label):
    mapping = {v:label+str(i) for i,v in enumerate(sorted({v for v in values if v is not None},reverse=True))}
    return [mapping.get(v) for v in values]


def assess():
    source = ROOT / "literature/notes/DOUBLE_EDGE_SOURCE_READINGS_2026-11-26.json"
    controls = {}
    for row in json.loads(source.read_bytes())["panels"]:
        left,right = [list(row[k].replace(" ","").replace("V","U")) for k in ("left","right")]
        name = row["id"]
        controls[name] = (left,right,row["direction"])
        if name.startswith("Sedulius_"):
            controls[name+"_masked"] = ([None if i in (7,9,14) else a for i,a in enumerate(left)],right,row["direction"])
    for name,section,canto,low,high,initials in (
        ("Dante_Purg12","Purgatorio","XII",25,63,"UUUUOOOOMMMMU"),
        ("Dante_Par19","Paradiso","XIX",115,141,"LLLUUUEEE")):
        left,right = dante(section,canto,low,high)
        if left[::3]!=initials:
            raise ValueError(f"Unexpected acrostic positions in {name}: {left[::3]}")
        controls[name] = (list(left),list(right),None)
        controls[name+"_tercets"] = (list(left[::3]),list(right[::3]),None)
    result, failures = {},[]
    for name,(left,right,expected) in controls.items():
        offsets = (0,1,-1) if expected else (0,)
        panels = {}
        for offset in offsets:
            scores = directions(left,right,offset)
            if scores != directions(renamed(left,"left"),renamed(right,"right"),offset):
                raise ValueError("Relabeling changed the decision")
            actual = [k for k,v in scores.items() if v["qualifies"]]
            wanted = [expected] if expected and offset==0 else []
            if actual != wanted:
                failures.append(dict(control=name,offset=offset,expected=wanted,actual=actual))
            panels[str(offset)] = scores
        result[name] = panels
    return dict(panels=result,failures=failures,all_pass=not failures)


if __name__ == "__main__":
    record = assess()
    dst = ROOT / "results/E2375/calibration.json"
    dst.parent.mkdir(parents=True,exist_ok=True)
    data = (json.dumps(record,indent=2,sort_keys=True)+"\n").encode()
    if dst.exists() and dst.read_bytes() != data:
        raise ValueError("Existing calibration differs")
    dst.write_bytes(data)
    print(record["all_pass"],record["failures"])
