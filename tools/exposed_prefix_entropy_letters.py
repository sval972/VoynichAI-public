"""Retrospective practice only. Each stage reads only its designated inputs."""
from collections import Counter
from hashlib import sha256
from itertools import accumulate
import json
from math import fsum, isclose, log2
from pathlib import Path
from random import Random
import sys

from tools.paired_marginal_letters import read_ordered

BASE = Path("results/preparation/phase1")
BOX = Path("tmp/phase1_further_passage")
PRIVATE = Path("tmp/exposed_marginal_predictions_20261214")
OUT = BASE / "exposed_prefix_entropy_letters"
MIX = BASE / "paired_key_mixture"
VIEWS = ("IT", "ZL")
AUTHORS = ("Guizot", "Sallust", "Villani")
SWAPS = {("Guizot", 2): (11, 24), ("Sallust", 1): (8, 17), ("Sallust", 2): (3, 25)}
PINS = {
    "layout": "12b025f87e5e83928b8c98faa5d511ebd8d45a02b088dccfa8ea523d49c5c7a9",
    "raw": "824e5734242f43fdfb3c62b6edc857673b2fb541ca8ee5fa77920b91933b1e33",
    "second": "457a28be90c9d2b190d18cb85497c93a4b53115e2238cbad076c35dd5819a635",
    "prefix": "c79234794fefa67d6af09f26987532e65428cee0384b8bd1651d1bcf00d263cf",
    "admission": "3155ebef6ea8d3da9a75d0e42bd1b9f7ebdeab2e2776985fda996cf98f8cba7d",
    "answers": "4cb1cd89db5d642606103aab115621b780916ac6512a0133acde670370529613",
}


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def key(obj):
    return sha256(encode(obj)).hexdigest()


def load(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return json.loads(raw)


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(encode(data))
    return key(data)


def roster():
    for a in AUTHORS:
        for i in range(4):
            arms = ["outside"] if a == "Villani" else ["full", "wrong_only", "switched"]
            if i < 2 and a != "Villani":
                arms.append("shuffled")
            for arm in arms:
                yield a, i, arm, key(["query", a, i, arm])[:24]


def layout():
    return load(BASE/"actual_line_geometry/shared_grade_layout.json", PINS["layout"])["plan"]


def fragment(seq, widths):
    assert len(seq) == sum(widths) and min(widths) >= 2
    bounds = list(accumulate(widths, initial=0))
    return [seq[a:b] for a, b in zip(bounds, bounds[1:])]


def entropy(lines):
    pairs = Counter((a, b) for line in lines for a,b in zip(line,line[1:]))
    prev = Counter()
    for (a,_), n in pairs.items():
        prev[a] += n
    total = pairs.total()
    direct = fsum(n*log2(prev[a]/n) for (a,_),n in pairs.items())/total
    def h(counts):
        return fsum(n/total*log2(total/n) for n in counts.values())
    assert isclose(direct, h(pairs)-h(prev), rel_tol=0, abs_tol=1e-12)
    return direct, total


def verbose(seq):
    return [v for x in seq for v in (x//6, 5+x%6)]


def invert(tape):
    assert len(tape)%2 == 0
    values = [6*a+b-5 for a,b in zip(tape[::2], tape[1::2])]
    assert all(0 <= x < 26 for x in values) and verbose(values) == tape
    return values


def entropy_stage():
    prefixes = load(BOX/"prefix.json", PINS["raw"])
    plan = layout()
    rows = []
    for a,i,arm,h in roster():
        if arm != "full":
            continue
        menu, seq = prefixes[h]
        assert set(menu) == {"F","L"} and len(seq)==480 and set(seq)<=set(range(26))
        for v in VIEWS:
            widths = [r[2] for r in plan["fitting"][v]]
            lines = fragment(seq, widths)
            clean, n = entropy(lines)
            renamed = [[25-x for x in line] for line in lines]
            restored = fragment(invert(verbose(seq)), widths)
            assert lines == restored and entropy(renamed) == entropy(restored) == (clean,n)
            coded = verbose(seq[:240])
            assert invert(coded) == seq[:240]
            hv, nn = entropy(fragment(coded,widths))
            assert n == nn == {"IT":463,"ZL":462}[v]
            rows.append(dict(author=a, trial=i, view=v, pairs=n, clean=clean, verbose=hv,
                             reversed=entropy([line[::-1] for line in lines])[0], renamed=clean, inverted=clean))
    for r in rows:
        ref = [s["clean"] for s in rows if s["view"]==r["view"] and s["author"]!=r["author"]]
        assert len(ref)==4
        r.update(other_range=[min(ref),max(ref)], clean_below=r["clean"]<min(ref),
                 clean_above=r["clean"]>max(ref), verbose_below=r["verbose"]<min(ref))
    write(OUT/"entropy.json",rows)


def positions(view, plan):
    rows = fragment(list(range(144)), [r[3] for r in plan["grade"]])
    if view=="IT":
        rows[2].append(rows[2][-1])
        rows[4].pop()
    assert list(map(len,rows)) == [r[2+VIEWS.index(view)] for r in plan["grade"]]
    return [i for row in rows for i in row]


def predict(author):
    fits = load(MIX/"prefix.json",PINS["prefix"])
    calls = load(MIX/"admission.json",PINS["admission"])
    ciphertext = load(BOX/"second.json",PINS["second"])
    plan=layout()
    rows=[]
    for a,i,arm,h in roster():
        if a!=author: continue
        for v in VIEWS:
            lock=fits["locks"][h][v]
            call=calls[h][v]["call"]
            k=len(set(lock["prefix"]))
            order=lock["order"]
            assert sorted(order)==list(range(26)) and set(lock["prefix"])==set(range(k))
            bank=fits["banks"][lock["bank"]][call] if call else None
            values=read_ordered(order,order[:k],bank,call is not None)
            modes=dict(zip(order,values,strict=True))
            counts=Counter(x for x in values if x is not None)
            collisions=sum(n for n in counts.values() if n>1)
            raw=ciphertext[h]
            assert len(raw)==144 and set(raw)<=set(order)
            for swap in ([None,SWAPS[(a,i)]] if arm=="full" and (a,i) in SWAPS else [None]):
                codes=raw if swap is None else [swap[1] if x==swap[0] else swap[0] if x==swap[1] else x for x in raw]
                pred=[modes[codes[j]] for j in positions(v,plan)]
                rows.append(dict(h=h,view=v,swap=swap,call=call,pred=pred,collisions=collisions))
    seal=write(PRIVATE/(author+".json"),rows)
    write(OUT/(author+".seal.json"),dict(sha256=seal,rows=len(rows)))


def grade():
    predictions=[]
    for a in AUTHORS:
        seal=json.loads((OUT/(a+".seal.json")).read_bytes())
        batch=load(PRIVATE/(a+".json"),seal["sha256"])
        assert len(batch)==seal["rows"]
        predictions.extend(batch)
    index={(r["h"],r["view"],tuple(r["swap"] or [])):r for r in predictions}
    assert len(index)==len(predictions)==70
    answers=load(BOX/"practice_key.json",PINS["answers"])
    cipher=load(BOX/"second.json",PINS["second"])
    plan=layout()
    rows=[]
    for a,i,arm,h in roster():
        owner,trial,method,lang,gold=answers[h]
        assert (owner,trial,method)==(a,i,arm) and len(gold)==144
        rng=Random(key(["enc",a,i,arm]))
        mapping=list(range(26)); rng.shuffle(mapping)
        perm=list(range(26))
        if arm=="switched":
            while any(j==x for j,x in enumerate(perm)): rng.shuffle(perm)
        assert [perm[mapping[x]] for x in gold]==cipher[h]
        for v in VIEWS:
            expected=[gold[j] for j in positions(v,plan)]
            for swap in ([(),SWAPS[(a,i)]] if arm=="full" and (a,i) in SWAPS else [()]):
                r=index.pop((h,v,swap))
                pred=r["pred"]
                exact=sum(x==y for x,y in zip(pred,expected,strict=True))
                abstain=pred.count(None)
                rows.append(dict(author=a,trial=i,arm=arm,view=v,swap=list(swap),call=r["call"],
                                 language=lang,exact=exact,wrong=144-exact-abstain,abstain=abstain,
                                 colliding_seen_handles=r["collisions"]))
    assert not index
    write(OUT/"letter_counts.json",rows)


if __name__ == "__main__":
    if sys.argv[1]=="entropy": entropy_stage()
    elif sys.argv[1]=="predict" and sys.argv[2] in AUTHORS: predict(sys.argv[2])
    elif sys.argv[1]=="grade": grade()
    else: raise SystemExit("unknown stage")
