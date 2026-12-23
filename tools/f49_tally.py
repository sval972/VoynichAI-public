"""Test a fixed modular tally. The feasibility entry point reads only unordered lengths."""
from collections import Counter
from functools import reduce
from itertools import product
import json
from math import gcd
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data/processed/corpus.sqlite3"
MANIFEST = ROOT / "data/metadata/folio_split.json"

OUT=ROOT/"results/E2365"
WITNESSES=("IT","ZL")
TAG="validation"


def connect():
    item=json.loads(MANIFEST.read_bytes())["f49"]
    if item["split"]!=TAG or "f49v" not in item["pages"]:
        raise ValueError("Ineligible physical group")
    return sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True)


def margins(db):
    panels=[]
    for w in WITNESSES:
        rows=db.execute("""SELECT json_extract(record_json,'$.locus_number'),
                json_extract(record_json,'$.text_without_comments') FROM loci
                WHERE folio_group='f49' AND page='f49v' AND split=? AND source_id=?
                AND locus_type='L0' ORDER BY 1""",(TAG,w)).fetchall()
        assert [k for k,v in rows]==list(range(1,52,2))
        panels.append([v for k,v in rows])
    return [a if a==b and re.fullmatch('[a-z]',a) else None for a,b in zip(*panels)][:21]


def interval(record):
    r=json.loads(record)
    n=r["boundaries"]
    drawings=sum(x in ("-","~") for x in r["inline_annotations"])
    if r["invalid_locus"] or "truncated" in r["flags"] or not all(r["segments"]):
        raise ValueError("Unbounded or empty count")
    return 1+n.count("certain")-drawings,1+len(n)


def lengths(db,w,*,ordered=False):
    if w not in WITNESSES:
        raise ValueError(w)
    where="""FROM loci WHERE folio_group='f49' AND page='f49v' AND split=?
             AND source_id=? AND locus_type='P0' AND json_extract(record_json,'$.locus_number') BETWEEN 2 AND 40"""
    if ordered:
        if not (OUT/"attempt.json").is_file():
            raise ValueError("No scoring attempt authorized")
        rows=db.execute("SELECT json_extract(record_json,'$.locus_number'),record_json "+where+" ORDER BY 1",(TAG,w))
        pairs=[(k,interval(r)) for k,r in rows]
        assert [k for k,r in pairs]==list(range(2,41,2))
        return [band for k,band in pairs]
    db.create_function("bounds",1,lambda r:json.dumps(interval(r)))
    bags=db.execute("SELECT bounds(record_json),COUNT(*) "+where+" GROUP BY 1",(TAG,w))
    return Counter({tuple(json.loads(b)):n for b,n in bags})


def models(labels,steps):
    """Every admissible modulus is a divisor of the common repeat-distance gcd."""
    pos=0
    first={}
    differences=[]
    for i,s in enumerate(labels):
        if s is not None:
            if s in first:
                differences.append(pos-first[s])
            else:
                first[s]=pos
        if i<len(steps):
            pos+=steps[i]
    if not differences:
        raise ValueError("No repeated label to bound the modulus")
    bound=reduce(gcd,differences)
    result={}
    for m in range(len(first),bound+1):
        if bound%m==0:
            mapping={s:p%m for s,p in first.items()}
            if len(set(mapping.values()))==len(first):
                result[m]=mapping
    return result


def plan(labels,bags):
    """Construct a positive known answer from each observed maximal-split length stock."""
    from random import Random
    rng=Random(2365)
    def layouts(stock):
        bag=list(stock.elements())
        for _ in range(60000):
            rng.shuffle(bag)
            # Three o..y intervals, three y..e steps, two p..o steps.
            # Reorder a sampled stock by algebraic equality constraints on those intervals.
            common=[x for x in set(bag) if bag.count(x)>=3]
            if not common:
                return
            y=rng.choice(sorted(common))
            rest=bag.copy()
            for i in range(3):
                rest.remove(y)
            options=[x for x in set(rest) if rest.count(x)>=2]
            if not options:
                continue
            p=rng.choice(sorted(options))
            rest.remove(p);rest.remove(p)
            spans=[(rest[j],rest[j+1]) for j in (0,2,4)]
            if len({sum(a) for a in spans})!=1 or sum(rest[6:10])!=sum(rest[10:13]):
                continue
            tape=[rest[13],*spans[0],y,*rest[6:10],p,*spans[1],y,*rest[10:13],p,*spans[2],y,rest[14]]
            for m,mapping in models(labels,tape).items():
                yield (m,tuple(sorted(mapping.items()))),tape
    tops_by_witness={}
    for w,bag in bags.items():
        tops=Counter()
        for (lo,hi),n in bag.items():
            tops[hi]+=n
        tops_by_witness[w]=tops
    it,zl=(tops_by_witness[w] for w in WITNESSES)
    remove=list((it-zl).elements())
    insert=list((zl-it).elements())
    assert len(remove)==len(insert)==2
    for signature,tape in layouts(it):
        for a in range(len(tape)):
            for b in range(a+1,len(tape)):
                if sorted([tape[a],tape[b]])!=sorted(remove):
                    continue
                for replacements in (insert,insert[::-1]):
                    other=tape.copy()
                    other[a],other[b]=replacements
                    mapping=models(labels,other).get(signature[0])
                    if mapping and tuple(sorted(mapping.items()))==signature[1]:
                        assert Counter(other)==zl
                        return {"IT":tape,"ZL":other}
    return None
