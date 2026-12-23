"""Compare documented short human samples with token-count-matched complete generated lines."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
import json
import random
import re
from statistics import mean,median
from zipfile import ZipFile

from src.statistics.campaign_books import ROOT,seed_for
from src.statistics.campaign_calibration import ROSTER
from tools.campaign_known_book import load_book


def human_lines(raw):
    selected=[]
    lost=Counter()
    for number,s in enumerate(raw.decode("utf-8-sig").splitlines(),1):
        words=s.split()
        if not words:
            lost["blank"]+=1
        elif len(words)<3:
            lost["under_three"]+=1
        elif any(not re.fullmatch("[a-z]+",w) for w in words):
            lost["non_lowercase_or_annotation"]+=1
        else:
            selected.append((number,words))
    return selected,dict(lost)


def statistics(lines):
    if not lines:
        return None
    positions=[mean(map(len,l[1:-1])) for l in lines]
    matches=sum(sum(a==b for a,b in combinations(l,2)) for l in lines)
    pairs=sum(len(l)*(len(l)-1)//2 for l in lines)
    return dict(words=sum(map(len,lines)),lines=len(lines),exact_pair_rate=matches/pairs,
                first_minus_interior=mean(len(l[0])-m for l,m in zip(lines,positions)),
                last_minus_interior=mean(len(l[-1])-m for l,m in zip(lines,positions)))


def matched(lines,banks,seed):
    remaining={f:{k:list(v) for k,v in bank.items()} for f,bank in banks.items()}
    rng=random.Random(seed)
    for bank in remaining.values():
        for items in bank.values():
            rng.shuffle(items)
    human=[]
    chosen=defaultdict(list)
    lost=[]
    for number,words in lines:
        k=len(words)
        if not all(bank.get(k) for bank in remaining.values()):
            lost.append(number)
            continue
        human.append(words)
        for f,bank in remaining.items():
            chosen[f].append(bank[k].pop())
    return human,chosen,lost


def main():
    base=ROOT/"results/E2359"
    samples=json.loads((base/"admission/human_samples.json").read_bytes())
    banks={}
    books={}
    hashes={}
    for family in ROSTER:
        file=base/"calibration_v1/reference"/(family+"_0")/"known_book.json.gz"
        book=load_book(file)
        by_size=defaultdict(list)
        for loc,words in book.items():
            by_size[len(words)].append(loc)
        banks[family]=by_size
        books[family]=book
        hashes[family]=sha256(file.read_bytes()).hexdigest()
    rows=[]
    with ZipFile(ROOT/"results/E981/v1/retained_source/archive.zip") as z:
        for s in samples:
            row={k:s[k] for k in ("text","group","specialist","writer_id","available")}
            rows.append(row)
            if not s["available"]:
                continue
            raw=z.read(s["text"]+".txt")
            if sha256(raw).hexdigest()!=s["sha256"]:
                raise ValueError("Unverified empirical document")
            lines,loss=human_lines(raw)
            retained,chosen,lost=matched(lines,banks,seed_for("human-width",s["text"]))
            row.update(eligible=len(lines),losses=loss,unmatched_line_numbers=lost,human=statistics(retained),
                       sampled_coordinates=dict(chosen),matched_models={
                           f:statistics([books[f][key] for key in cases]) for f,cases in chosen.items()})
    results={}
    for group in sorted({s["group"] for s in samples}):
        subset=[r for r in rows if r["group"]==group]
        used=[r for r in subset if r.get("human")]
        metrics=("exact_pair_rate","first_minus_interior","last_minus_interior")
        results[group]=dict(listed=len(subset),available=sum(r["available"] for r in subset),
            matched_documents=len(used),matched_lines=sum(r["human"]["lines"] for r in used),
            human_median={k:median(r["human"][k] for r in used) for k in metrics} if used else {},
            median_paired_differences={f:{k:median(r["human"][k]-r["matched_models"][f][k] for r in used)
                                          for k in metrics} for f in ROSTER} if used else {})
    output=base/"human_matched_controls.json"
    output.write_bytes((json.dumps(dict(sources=hashes,cohorts=results,documents=rows),indent=1)+"\n").encode())
    print({g:(s["matched_documents"],s["matched_lines"],s["human_median"]) for g,s in results.items()})


if __name__=="__main__":
    main()
