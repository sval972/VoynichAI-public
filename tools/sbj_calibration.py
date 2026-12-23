"""Known-answer and false-location controls for E2367. No native source retrieval."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import mean
import unicodedata
from zipfile import ZipFile

from tools.sbj_gap_panel import comparison_cases, panel
from tools.sbj_opportunity import ROOT
from tools.sbj_training_inventory import near_center

ARCHIVE = ROOT/"literature/raw/UNIHAN_17/Unihan.zip"
OUT = ROOT/"results/E2367/calibration.json"
MODES = ("correct", "shift", "shuffle")


def readings(chars, field):
    if sha256(ARCHIVE.read_bytes()).hexdigest()!="f7a48b2b545acfaa77b2d607ae28747404ce02baefee16396c5d2d7a8ef34b5e":
        raise ValueError("Unihan source changed")
    table = {}
    with ZipFile(ARCHIVE) as archive:
        for b in archive.open("Unihan_Readings.txt"):
            if not b.startswith(b"U+"):
                continue
            code, key, value = b.decode().rstrip().split("\t")
            ch = int(code[2:],16)
            if key==field and ch in chars:
                first = unicodedata.normalize("NFD",value.split()[0].lower())
                table[ch] = re.sub("[^a-z]","",first)
    if table.keys()!=chars or not all(table.values()):
        raise ValueError("Missing reading")
    return table


def windows(gaps, table, mode):
    result = {}
    for entry,(m,segments) in gaps.items():
        for g,gap in enumerate(segments):
            order = list(range(len(gap)))
            if m["split"]=="validation":
                if mode=="shift":
                    order=order[1:]+order[:1]
                elif mode=="shuffle":
                    order.sort(key=lambda j:sha256(f"E2367|{entry}|{g}|{j}".encode()).digest())
            stream="".join(table[gap[i]] for i in order)
            for i in range(len(gap)):
                center=((len(stream)+1)*(2*i+1)+(len(gap)+1))//(2*(len(gap)+1))
                result[entry,g,i]="".join(stream[j] if 0<=j<len(stream) else "." for j in range(center-18,center+18))
    return result


@lru_cache(maxsize=8192)
def features(window):
    return frozenset(near_center(window,(2,3,4,5)))


def similarity(a,b):
    return max((len(x) for x in features(a)&features(b)), default=0)


def eligible_panel(leaves):
    overall=mean(leaves.values())
    omitted={g:mean(v for leaf,v in leaves.items() if leaf!=g) for g in leaves}
    positive=(overall>=Fraction(2,3) and sum(v>Fraction(1,2) for v in leaves.values())>=4
              and min(leaves.values())>=Fraction(1,2) and min(omitted.values())>=Fraction(3,5))
    return overall,omitted,positive


def grade(cases, values):
    rows=[]
    gaps=defaultdict(list)
    for row,refs in cases:
        entry,g,i,j,ch,leaf=row
        a,b=values[entry,g,i],values[entry,g,j]
        diffs=defaultdict(list)
        for ref,h,k,l,_,train_leaf in refs:
            x,y=values[ref,h,k],values[ref,h,l]
            diffs[train_leaf].append(Fraction(similarity(x,a)-similarity(x,b)-similarity(y,a)+similarity(y,b)))
        delta=mean(mean(v) for v in diffs.values())
        credit=Fraction(1) if delta>0 else Fraction(0) if delta<0 else Fraction(1,2)
        rows.append(dict(entry=entry,gap=g,position=i,margin=str(delta),credit=str(credit)))
        gaps[leaf,entry,g].append(credit)
    entries=defaultdict(list)
    for (leaf,entry,g),v in gaps.items():
        entries[leaf,entry].append(mean(v))
    by_leaf=defaultdict(list)
    for (leaf,entry),v in entries.items():
        by_leaf[leaf].append(mean(v))
    leaves={leaf:mean(v) for leaf,v in by_leaf.items()}
    overall,omitted,support=eligible_panel(leaves)
    return dict(rows=rows,leaves={k:str(v) for k,v in leaves.items()},overall=str(overall),
                omissions={k:str(v) for k,v in omitted.items()},support=support)


def calibration():
    groups,excluded=panel()
    cases=comparison_cases(groups,excluded)
    if len(cases)!=24 or len({r[0][5] for r in cases})!=5:
        raise ValueError("Panel changed")
    chars={x for m,gaps in groups.values() for gap in gaps for x in gap}
    result = {}
    for field in ("kMandarin","kCantonese"):
        table=readings(chars,field)
        for mode in MODES:
            result[field+"_"+mode]=grade(cases,windows(groups,table,mode))
    return result


if __name__=="__main__":
    result=calibration()
    raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    OUT.parent.mkdir(exist_ok=True,parents=True)
    if OUT.exists() and OUT.read_bytes()!=raw:
        raise ValueError("Existing calibration differs")
    OUT.write_bytes(raw)
    for name,res in result.items():
        print(name,res["overall"],res["support"],res["leaves"])
