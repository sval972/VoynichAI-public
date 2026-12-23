"""Test within-panel spelling resemblance at nearby source-annotated bearings."""
from collections import Counter, defaultdict
from itertools import combinations, product
import numpy as np
from src.corpus.train_label_prose import CLOCK
from src.statistics.calendar_caption_inventory import PAGES, captions
from src.statistics.page_edit_support import edit_distance

DRAWS = 4095


def clock_value(row):
    items = row["inline_annotations"]
    if len(items)!=1:
        return None
    m = CLOCK.fullmatch(items[0])
    return (int(m[1])%12)*60+int(m[2]) if m else None


def located(rows, split):
    views = captions(rows,split)
    coords = defaultdict(dict)
    for r in rows:
        if r["page"] in PAGES and r["locus_type"]=="Lz":
            coords[r["page"],r["locus_id"]][r["source_id"]] = clock_value(r)
    output = {}
    for v,pages in views.items():
        selected = {}
        for p,records in pages.items():
            found = []
            for locus,words in records:
                z,it = (coords[p,locus][s] for s in ("ZL","IT"))
                if len(words)==1 and z is not None and (it is None or it==z):
                    found.append((locus,z,words[0]))
            selected[p] = sorted(found)
        output[v] = selected
    return output


def panel(rows, rng, audit, draws=DRAWS):
    n = len(rows)
    strata = defaultdict(list)
    sim = np.zeros((n,n))
    for i,(_,_,w) in enumerate(rows):
        strata[len(w)].append(i)
        for j,(_,_,v) in enumerate(rows[:i]):
            sim[i,j] = sim[j,i] = 1-edit_distance(w,v)/max(len(w),len(v))
    near = []
    expected = []
    for i,j in combinations(range(n),2):
        diff = abs(rows[i][1]-rows[j][1])
        if not 0 < min(diff,720-diff) <= 60:
            continue
        near.append((i,j))
        options = [sim[a,b] for a,b in product(strata[len(rows[i][2])],strata[len(rows[j][2])]) if a!=b]
        expected.append(sum(options)/len(options))
    detail = dict(labels=n,distinct_angles=len({r[1] for r in rows}),near_pairs=len(near),
                  coordinates=rows)
    if not near:
        return dict(**detail,observed=None,expected=None,eligible=False), None
    i,j = np.array(near).T
    truth = float(sim[i,j].mean())
    mean = sum(expected)/len(expected)
    perm = np.tile(np.arange(n),(draws,1))
    for members in strata.values():
        if len(members)>1:
            # Independent random permutations on each draw within this length.
            order = np.argsort(rng.random((draws,len(members))),axis=1,kind="stable")
            perm[:,members] = np.array(members)[order]
    simulated = sim[perm[:,i],perm[:,j]].mean(axis=1)
    if audit:
        for k in (0,draws//2,draws-1):
            assert sorted(perm[k])==list(range(n))
            assert all(len(rows[i][2])==len(rows[j][2]) for i,j in enumerate(perm[k]))
            literal = sum(1-edit_distance(rows[perm[k,a]][2],rows[perm[k,b]][2])/
                          max(len(rows[perm[k,a]][2]),len(rows[perm[k,b]][2])) for a,b in near)/len(near)
            assert abs(literal-simulated[k])<1e-12
    eligible = n>=6 and len(near)>=3 and np.ptp(simulated)>1e-12
    return dict(**detail,observed=truth,expected=mean,eligible=bool(eligible)), simulated-mean


def assess(pages, audit):
    rng = np.random.default_rng(2317)
    grouped = defaultdict(list)
    details = {}
    for p in sorted(pages):
        d, null = panel(pages[p],rng,audit)
        details[p] = d
        if d["eligible"]:
            grouped[p[:3]].append((d["observed"]-d["expected"],null))
    effects = {g:float(np.mean([v for v,_ in rs])) for g,rs in grouped.items()}
    if not effects:
        return dict(pages=details,groups=effects,effect=None,upper_p=None,passes=False)
    null = np.mean([np.mean([a for _,a in rs],axis=0) for rs in grouped.values()],axis=0)
    effect = float(np.mean(list(effects.values())))
    pvalue = float((1+(null>=effect-1e-12).sum())/(1+len(null)))
    return dict(pages=details,groups=effects,effect=effect,upper_p=pvalue,
                passes=len(effects)==2 and min(effects.values())>.05 and pvalue<=.025)
