"""Bounds on reusable lists when every panel may reorder its caption slots."""
from collections import Counter, defaultdict
from src.corpus.train_label_prose import readiness

PAGES = {"f71r":15,"f71v":15,"f72r1":15,"f72r2":29,"f72r3":30,
         "f72v1":30,"f72v2":30,"f72v3":30}


def captions(rows, split):
    submitted = defaultdict(dict)
    for r in rows:
        group, page = r["folio_group"], r["page"]
        assert r["split"]=="train" and split[group]["split"]=="train" and page in split[group]["pages"]
        if page not in PAGES or r["locus_type"]!="Lz":
            continue
        source, locus = r["source_id"], r["locus_id"]
        assert source in ("ZL","IT") and source not in submitted[page,locus]
        submitted[page,locus][source] = r
    appearances = Counter(p for p,_ in submitted)
    assert dict(appearances)==PAGES
    views = {v:{p:[] for p in PAGES} for v in ("ZL","IT","AGREE")}
    for (p, locus), records in sorted(submitted.items()):
        assert set(records)=={"ZL","IT"}
        clear = {}
        for source, r in records.items():
            if readiness(r)["plain"]:
                words = r["strict_tokens"]
                clear[source] = tuple(words)
                views[source][p].append((locus, words))
        if len(clear)==2 and clear["ZL"]==clear["IT"] and records["ZL"]["text_without_comments"]==records["IT"]["text_without_comments"]:
            views["AGREE"][p].append((locus, clear["ZL"]))
    return views


def optimum(panels, capacity, audit):
    # The kth copy of a form explains exactly one extra caption in each panel containing >=k.
    stock = sorted(set().union(*(c.keys() for c in panels)))
    weights = sorted([(sum(c[w]>=k for c in panels),w,k)
                      for w in stock for k in range(1,max(c[w] for c in panels)+1)],
                     key=lambda t:(-t[0],t[1],t[2]))
    budget = Counter(w for _,w,_ in weights[:capacity])
    total = sum(sum(c.values()) for c in panels)
    errors = total-sum(n for n,_,_ in weights[:capacity])
    if audit:
        # Optimize each full word's multiplicity directly with integer knapsack.
        dp = [0]*(capacity+1)
        for w in stock:
            coverage = [sum(min(n,c[w]) for c in panels)
                        for n in range(1+min(capacity,max(c[w] for c in panels)))]
            dp = [max(dp[j-i]+coverage[i] for i in range(min(j,len(coverage)-1)+1))
                  for j in range(capacity+1)]
        assert total-dp[-1]==errors
    assert sum(sum((c-budget).values()) for c in panels)==errors
    return dict(observed=total,required_entries=len(weights),exceptions=errors,
                per_page=[sum((c-budget).values()) for c in panels],
                optimal_inventory=dict(sorted(budget.items())))


def assess(pages, audit):
    levels = {}
    for tag, group, n in (("three_15",[p for p in PAGES if PAGES[p]==15],15),
                           ("four_30",[p for p in PAGES if PAGES[p]==30],30),
                           ("all_eight",list(PAGES),30),
                           ("f71_only",[p for p in PAGES if p.startswith("f71")],30),
                           ("f72_only",[p for p in PAGES if p.startswith("f72")],30)):
        result = {}
        for name in ("joined","single"):
            panels = [Counter("".join(ws) for _,ws in pages[p] if name=="joined" or len(ws)==1)
                      for p in group]
            assert all(sum(c.values())<=n for c in panels)
            result[name] = {str(r):optimum(panels,n*r,audit) for r in (1,2)}
        levels[tag] = dict(pages=group,n=n,measurements=result)
    return levels
