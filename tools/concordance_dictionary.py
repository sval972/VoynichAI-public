"""Predict a hidden written type from the sets of passages in which it appears."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json

from tools.john_concordance import BOOKS, manuscript, panel


def excluded(freq):
    return set(sorted(freq,key=lambda w:(-freq[w],w))[:20])


def predict(profile,candidates):
    high = F(0)
    winners = []
    for word,other in candidates.items():
        common = len(profile & other)
        if 2*common<len(profile | other):
            continue
        similarity = F(common,len(profile | other))
        if similarity>high:
            high,winners = similarity,[word]
        elif similarity==high:
            winners.append(word)
    return winners[0] if len(winners)==1 else None


def forecasts(book):
    d,t,pairs,held = panel(book)
    df,tf = Counter(),Counter()
    donor = defaultdict(set)
    target = defaultdict(set)
    loc,swap = {},{}
    for leaf,a,b in pairs:
        for v,wrong in [(a,b),(b,a)]:
            loc[v],swap[v] = leaf,wrong
            df.update(d[v][1])
            tf.update(t[v][1])
            for word in d[v][1]:
                donor[word].add(v)
            for w in t[v][1]:
                target[w].add(v)
    banned,common = excluded(df),excluded(tf)
    by_verse = {w:s for w,s in donor.items() if w not in banned}
    by_leaf = {w:{loc[v] for v in s} for w,s in by_verse.items()}
    rows = []
    for w,vs in sorted(target.items()):
        ls = {loc[v] for v in vs}
        if w in common or len(vs)<3 or min(len(ls),len(held[w]))<2:
            continue
        rows.append(dict(id=w,first=min(ls),fit_leaves=sorted(ls),held_leaves=sorted(held[w]),
                         exact=predict(vs,by_verse),coarse=predict(ls,by_leaf),
                         swapped=predict({swap[v] for v in vs},by_verse)))
    return rows


def token(word):
    return sha256(word.encode()).hexdigest() if word is not None else None


def hide(rows):
    return [dict(r,**{k:token(r[k]) for k in ("exact","coarse","swapped")}) for r in rows]


def decision(rows):
    table = {}
    for omit in [None,*sorted({r["first"] for r in rows})]:
        keep = [r for r in rows if r["first"]!=omit]
        scores = [F(sum(r[k] is not None and r[k]==r["reference"] for r in keep),len(keep))
                  for k in ("exact","coarse","swapped")]
        a,c,w = scores
        table[str(omit) if omit is not None else "full"] = [a,c,w,a-c,a-w]
    margins = [F(1,2),F(1,10),F(1,4)]
    cols = [0,3,4]
    failed = [name for col,threshold,name in zip(cols,margins,["accuracy","gain_coarse","gain_swapped"])
              if all(v[col]<threshold for v in table.values())]
    if all(all(v[col]>=bar for col,bar in zip(cols,margins)) for v in table.values()):
        verdict = "support"
    elif failed:
        verdict = "clear_failure"
    else:
        verdict = "inconclusive"
    return dict(decision=verdict,failed=failed,rows={k:list(map(str,v)) for k,v in table.items()})


def calibration():
    raw,blind = manuscript("01",reveal=True),manuscript("01")
    key = {}
    for v,(g,values) in raw.items():
        for w,y in zip(blind[v][1],values,strict=True):
            if key.setdefault(w,y)!=y:
                raise ValueError("Identity changed")
    rs = hide(forecasts("01"))
    return [dict(r,reference=token(key[r["id"]])) for r in rs]


if __name__=="__main__":
    for name in ("01","05"):
        rows = forecasts(name)
        print(BOOKS[name],len(rows),"different from coarse and swapped",
              *[sum(r["exact"]!=r[k] for r in rows) for k in ("coarse","swapped")])
    print("Calibration",decision(calibration()))
