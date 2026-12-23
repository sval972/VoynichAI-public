"""A worked unit comparison using three printed rows of Gabbrielli key 3."""
from collections import Counter
from functools import lru_cache
from hashlib import md5,sha256
from itertools import pairwise
import json,math
from pathlib import Path


def conditional(pairs):
    pairs=Counter(pairs)
    counts=Counter()
    for (x,y),n in pairs.items():counts[x]+=n
    return sum(n*math.log2(counts[x]/n) for (x,_),n in pairs.items())/pairs.total()


def lengths(plain,table):
    @lru_cache(None)
    def paths(i):
        if i==len(plain):return (0,()),(0,())
        opts=[]
        for part,code in table:
            if plain.startswith(part,i):
                for rest in paths(i+len(part)):
                    if rest is not None:opts.append((len(code)+rest[0],(code,)+rest[1]))
        return (min(opts),max(opts)) if opts else (None,None)
    return paths(0)


def main():
    # Selection fixed by three adjacent Roman-number rows in key 3, column
    # three. The independent continuous dispatch plaintext remains unavailable.
    groups=["XXIII","XVII","XXVI"]
    edges=list(pairwise("".join(groups)))
    internal=[p for g in groups for p in pairwise(g)]
    across=[(a[-1],b[0]) for a,b in pairwise(groups)]
    assert Counter(edges)==Counter(internal)+Counter(across)
    def contribution(terms):
        totals=Counter(x for x,y in edges); both=Counter(edges)
        return sum(math.log2(totals[x]/both[x,y]) for x,y in terms)/len(edges)
    total=conditional(edges)
    assert math.isclose(contribution(internal)+contribution(across),total)
    # One-character placeholders stand for the separate printed letter entries.
    # Deliberately a subtable. No claim these are extrema of the full repertoire.
    table=list(zip(("est","set","sum"),groups))+[(x,"@") for x in "estum"]
    limits=lengths("estsetsum",table)
    assert [r[0] for r in limits]==[9,13]
    # Independent enumeration of every segmentation for this tiny example.
    spell="estsetsum"; lens=[]
    for mask in range(1<<(len(spell)-1)):
        cuts=[0]+[i+1 for i in range(len(spell)-1) if mask&(1<<i)]+[len(spell)]
        stock=dict(table)
        if all(spell[i:j] in stock for i,j in pairwise(cuts)):
            lens.append(sum(len(stock[spell[i:j]]) for i,j in pairwise(cuts)))
    assert (min(lens),max(lens))==(9,13)
    src=Path("literature/raw/MILAN_1424")
    meta=json.loads((src/"dataset.json").read_bytes())["data"]["latestVersion"]
    receipts=[]
    for rec in meta["files"]:
        d=rec["dataFile"];p=src/d["filename"]
        if not p.exists():continue
        bs=p.read_bytes()
        assert not rec["restricted"] and md5(bs).hexdigest()==d["md5"] and len(bs)==d["filesize"]
        receipts.append(dict(frame=p.name,id=d["id"],sha256=sha256(bs).hexdigest()))
    return dict(unit_example=dict(groups=groups,group_bigrams=2,group_H=conditional(pairwise(groups)),
                   constituent_bigrams=len(edges),constituent_H=total,inside=len(internal),between=len(across),
                   inside_contribution=contribution(internal),between_contribution=contribution(across),
                   subtable_length_witnesses=limits),metadata_sha256=sha256((src/"dataset.json").read_bytes()).hexdigest(),
                   frame_receipts=receipts,deposit_version=meta["versionNumber"],licence=meta["license"]["name"])

if __name__=="__main__":
    out=main()
    print(out["unit_example"])
    Path("results/preparation/milan_key_unit_control.json").write_text(json.dumps(out,indent=2)+"\n")
