"""Book III external calibration. No native text or vocabulary is read."""
from collections import Counter
import csv
import gzip
from itertools import product
import json
from os.path import commonprefix
import random
import re
from src.statistics.campaign_generators import ROOT, check, known_lines
from tools.second_sign_calibration import TABLES, fold

SOURCE = ROOT/"literature/raw/POLYGRAPHIA/book_iii_dictionary.csv"
OUT = ROOT/"results/E2373"
BUDGET = 193


def candidates(word):
    return {word[:len(word)-k] for k in range(min(2,len(word))+1)}


def cover(words):
    roots = set()
    witness = []
    for word in sorted(set(words),key=lambda x:(-len(x),x)):
        if roots.isdisjoint(candidates(word)):
            roots.add(word[:max(0,len(word)-2)])
            witness.append(word)
    return roots,witness


def certificate(words):
    types = set(words)
    roots,witness = cover(types)
    if any(candidates(w).isdisjoint(roots) for w in types):
        raise ValueError("Invalid cover")
    occupied = set()
    for w in witness:
        options = candidates(w)
        if not occupied.isdisjoint(options):
            raise ValueError("Overlapping lower-bound witnesses")
        occupied.update(options)
    if len(roots)!=len(witness):
        raise ValueError("Certificate gap")
    n = len(types)
    return dict(types=n,minimum=len(roots),error_budget=n//50,
                exceeds=len(roots)-n//50>BUDGET, fits=len(roots)<=BUDGET)


def binary_check():
    words = ["".join(x) for k in range(1,4) for x in product("ab",repeat=k)]
    nsets = 1<<len(words)
    costs = [len(words)+1]*nsets
    costs[0] = 0
    for root in [""]+words:
        mask = sum(1<<i for i,w in enumerate(words) if root in candidates(w))
        for s in range(nsets):
            costs[s|mask] = min(costs[s|mask],costs[s]+1)
    for bit in range(len(words)):
        for s in range(nsets):
            if not (s>>bit)&1:
                costs[s] = min(costs[s],costs[s|(1<<bit)])
    for s,cost in enumerate(costs):
        selected = [w for i,w in enumerate(words) if (s>>i)&1]
        if certificate(selected)["minimum"]!=cost:
            raise ValueError("Brute force disagreed")
    return nsets


def dictionaries():
    check(SOURCE,"fe3f24a46dbc6b655eab8dbbd75addf84ee4a7dbd387ad802af75d02edfe5b4d")
    with SOURCE.open(encoding="utf-8-sig",newline="") as f:
        header,*rows = csv.reader(f,skipinitialspace=True)
    data = json.loads(TABLES.read_bytes())
    if "".join(header)!=data["row"] or len(rows)!=131 or any(len(r)!=24 for r in rows):
        raise ValueError("Dictionary dimensions or alphabet")
    replacement = []
    hybrid = rows.copy()
    for col in data["iii"]:
        scores = [sum(a==b for a,b in zip(r,col,strict=True)) for r in rows]
        i = max((j for j in range(len(rows)) if j not in replacement),key=scores.__getitem__)
        replacement.append(i)
        hybrid[i] = col
    return rows,hybrid,replacement


def other_vocabulary(rows):
    endings = [[w[len(commonprefix(row)):] for w in row] for row in rows[:3]]
    if any(len(set(e))!=24 for e in endings):
        raise ValueError("Ambiguous foil settings")
    return [root+suffix for i,chars in enumerate(product("abcde",repeat=4))
            if i<300 for root in ["".join(chars)] for suffix in endings[i%3]]


def natural_panels():
    for name in ("GEN","EXO","LEV"):
        with gzip.open(ROOT/f"results/E055/v1/Latin_{name}_tokens.jsonl.gz","rt",encoding="utf8") as f:
            words = [t["surface"] for line in f for t in json.loads(line)["tokens"] if t["eligible"] and t["kind"]=="word"]
        yield name,[fold(w) for w in words[:836]]
    words = [w for _,line in known_lines("divina_commedia.txt") for w in re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*",line)]
    for i in (0,3000,6000):
        yield f"IT{i}",[fold(w) for w in words[i:i+836]]


def run():
    fixtures = binary_check()
    rows,hybrid,replaced = dictionaries()
    counts = [certificate(r)["minimum"] for r in rows]
    if sum(counts)!=169:
        raise ValueError("Source capacity mismatch")
    tables = {"author":sum(rows,[]),"print_hybrid":sum(hybrid,[]),"productive_foil":other_vocabulary(rows)}
    results = {}
    for name,words in tables.items():
        bank = sorted(set(words))
        panels = {"full":bank} if name!="productive_foil" else {}
        for seed in range(23730,23736):
            for n in (391,448):
                panels[f"{seed}_{n}"] = random.Random(seed).sample(bank,n)
        for key,sub in panels.items():
            stats = certificate(sub)
            renamed = [tuple(ord(c)*13+73 for c in w) for w in sub]
            if certificate(renamed)!=stats:
                raise ValueError("Renaming altered the outcome")
            results[f"{name}/{key}"] = stats
    permuted = [word for r in rows for word in r[::-1]]
    if certificate(permuted)!=results["author/full"]:
        raise ValueError("Row-label permutation changed a word-set answer")
    natural = {name:certificate(words) for name,words in natural_panels()}
    checks = dict(real=all(v["fits"] for k,v in results.items() if not k.startswith("productive_foil")),
                  productive=all(v["exceeds"] for k,v in results.items() if k.startswith("productive_foil")),
                  latin=sum(natural[k]["exceeds"] for k in ("GEN","EXO","LEV"))>=2,
                  italian=sum(v["exceeds"] for k,v in natural.items() if k.startswith("IT"))>=2)
    return dict(binary_cases=fixtures,column_counts=counts,replaced_columns=[i+1 for i in replaced],
                panels=results,natural=natural,checks=checks,all_pass=all(checks.values()))


if __name__=="__main__":
    result = run()
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"calibration.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(result["checks"],result["natural"],result["replaced_columns"])
