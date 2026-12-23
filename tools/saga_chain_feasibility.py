"""Enumerate seed chains and the dictionary weight they could jointly support."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations
import json
import sys

import numpy as np

from tools.saga_lexicon_gate import OUT, check_sources, encode
from tools.saga_masked_audit import DONOR, TARGET, VISIBLE, parse, signatures


def starts(sheets):
    total = 0
    offsets = {}
    for p,rs in sheets.items():
        offsets[p] = total
        total += len(rs)
    return offsets


def run(folder):
    check_sources()
    d,t = parse(DONOR),parse(TARGET)
    seeds = json.loads((folder/"design.json").read_bytes())["seeds"]
    rows = json.loads((folder/"forecasts.json").read_bytes())
    ids = {r["identity"] for r in rows}
    ds,ts = starts(d),starts(t)
    dc,db = signatures(d,1)
    tc,tb = signatures(t,33)
    di,ti = dict(zip(dc,range(len(dc)))),dict(zip(tc,range(len(tc))))
    x,y,details = [],[],[]
    votes = defaultdict(list)
    for n,s in enumerate(seeds):
        p,i,q,j = s["page"],s["start"],s["donor_page"],s["donor_start"]
        x.append(ts[p]+i)
        y.append(ds[q]+j)
        h = tb[ti[p,i]]
        hits = db[:,h].sum(axis=1)
        unions = db.sum(axis=1)+h.sum()-hits
        idx = di[q,j]
        scores = hits/unions
        scores[idx] = -1
        runner = np.argmax(scores)
        val = F(int(hits[idx]),int(unions[idx]))
        for k in VISIBLE:
            who,answer = t[p][i+k][0],d[q][j+k][1]
            if who and answer:
                votes[who].append((n,k,encode(answer)))
        details.append(dict(seed=n,target=[p,i,x[-1]],donor=[q,j,y[-1]],target_pairs=int(h.sum()),
                            donor_pairs=int(db[idx].sum()),shared=int(hits[idx]),jaccard=str(val),
                            margin=str(val-F(int(hits[runner]),int(unions[runner])))))
    provenance = {i:votes[i] for i in sorted(ids)}
    for detail in details:
        detail["types"] = sum(any(s==detail["seed"] for s,k,pred in vs) for vs in provenance.values())
    monotone = []
    coherent = []
    for length in range(1,len(seeds)+1):
        for seq in combinations(range(len(seeds)),length):
            gaps = [F(y[b]-y[a],x[b]-x[a]) for a,b in zip(seq,seq[1:])]
            if any(g<=0 for g in gaps):
                continue
            covered = {i for i,vs in provenance.items() if any(s in seq for s,k,v in vs)}
            held = [r for r in rows if r["identity"] in covered]
            credit = F(len(covered),len(ids))
            centers = {seeds[s]["page"][:-1] for s in seq}
            donor_centers = {seeds[s]["donor_page"][:-1] for s in seq}
            attribution = Counter()
            for i in covered:
                for c in {seeds[s]["page"][:-1] for s,k,v in provenance[i] if s in seq}:
                    attribution[c] += 1
            rec = dict(seeds=list(seq),types=len(covered),lexemes=len({r["prediction"] for r in held}),
                       rows=len(held),leaves=len({r["group"] for r in held}),perfect=str(credit),
                       scenario=str(F(944,1000)*credit))
            rec["eligible"] = (rec["types"]>=25 and rec["lexemes"]>=20 and rec["rows"]>=250
                               and rec["leaves"]>=8 and min(len(centers),len(donor_centers))>=3
                               and 2*max(attribution.values(),default=0)<=len(covered))
            monotone.append(rec)
            if all(F(1,4)<=g<=4 for g in gaps):
                coherent.append(rec)
    def summary(chains):
        return dict(chains=len(chains),max_weight=max(chains,key=lambda r:r["types"]),
                    max_rows=max(chains,key=lambda r:r["rows"]),max_seeds=max(len(r["seeds"]) for r in chains),
                    eligible=sum(r["eligible"] for r in chains))
    out = dict(seeds=details,provenance=provenance,monotone=summary(monotone),coherent=summary(coherent),
               eligible=[r for r in coherent if r["eligible"]],coherent_chains=coherent)
    out["repeated_seed_identities"] = dict(Counter("conflict" if len({v for s,k,v in vs})>1 else "consistent"
                                  for vs in votes.values() if len({s for s,k,v in vs})>=2))
    print(json.dumps({k:out[k] for k in ["monotone","coherent","eligible","repeated_seed_identities"]},indent=1))
    (folder/"revision_feasibility.json").write_bytes((json.dumps(out,indent=1,sort_keys=True)+"\n").encode())


if __name__=="__main__":
    run(OUT/"normalization_revision" if sys.argv[1:]==["revision"] else OUT)
