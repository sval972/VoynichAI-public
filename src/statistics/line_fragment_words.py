"""Held-leaf lexical and local-junction evidence for words broken at recorded line ends."""
from collections import Counter, defaultdict
from functools import lru_cache
import statistics

from src.statistics.page_turn_repetition import native_edge


def collect(rows,split):
    pages=defaultdict(list)
    for r in rows:
        g,p=r["folio_group"],r["page"]
        assert r["split"]==split[g]["split"]=="train" and p in split[g]["pages"]
        if g not in ("f1","f116"):
            pages[r["source_id"],g,p].append(r)
    views={v:dict(words={},spaces={},seams={}) for v in ("ZL","IT")}
    for (v,g,p),ps in pages.items():
        slots=views[v]
        prev=None
        for r in sorted(ps,key=lambda r:r["source_line_start"]):
            n=r["locus_number"]
            if r["locus_type"] not in ("P0","P1") or r["locus_id"]=="f111r.14":
                prev=None
                continue
            edge=native_edge(r)
            ws=edge["words"] or []
            for i in range(1,len(ws)-1):
                pos=(g,p,n,i,len(ws))
                slots["words"][pos]=ws[i]
                if i+2<len(ws):
                    slots["spaces"][pos]=(ws[i],ws[i+1])
            if prev and n==prev[0]+1 and "%" not in r["inline_annotations"] and edge["first"]:
                slots["seams"][g,p,n]=(prev[1],edge["first"])
            prev=(n,edge["last"]) if edge["last"] and "$" not in r["inline_annotations"] else None
    views["AGREE"]={kind:{k:w for k,w in slots.items() if views["IT"][kind].get(k)==w}
                    for kind,slots in views["ZL"].items()}
    return views


def evidence(stock, audit):
    # Match the exact available side widths (one or two) at an interior cut.
    features=set()
    if audit:
        for word in stock:
            for a in (1,2):
                for b in (1,2):
                    for i in range(len(word)-a-b+1):
                        features.add((word[i:i+a],word[i+a:i+a+b]))
    else:
        for word in stock:
            for i in range(1,len(word)):
                for a in range(1,min(i,2)+1):
                    for b in range(1,min(len(word)-i,2)+1):
                        features.add((word[i-a:i],word[i:i+b]))
    def lookup(left,right):
        return (int(left+right in stock),int((left[-2:],right[:2]) in features))
    return lookup


def analyze(view,audit):
    words=defaultdict(Counter)
    spaces=defaultdict(Counter)
    seams=defaultdict(list)
    for k,w in view["words"].items():
        words[k[0]][w]+=1
    for k,ab in view["spaces"].items():
        spaces[k[0]][ab]+=1
    for (g,p,n),ab in sorted(view["seams"].items()):
        seams[g].append((p,n,*ab))
    allwords=sum(words.values(),Counter())
    measures={}
    for g,records in seams.items():
        stock=set(allwords-words[g])
        lookup=evidence(stock,audit)
        by_width=defaultdict(list)
        for (a,b),num in spaces[g].items():
            by_width[len(a),len(b)].append((a,b,num))
        @lru_cache(None)
        def controls(a,b):
            neg=by_width[a,b]
            pos=[(w[:a],w[a:],num) for w,num in words[g].items() if len(w)==a+b]
            out=[]
            for pairs in (neg,pos):
                total=sum(num for x,y,num in pairs)
                hits=[sum(lookup(x,y)[j]*num for x,y,num in pairs) for j in range(2)]
                out.append([total,*hits])
            return out
        rows=[]
        matched=[]
        for p,n,left,right in records:
            observed=lookup(left,right)
            negative,positive=controls(len(left),len(right))
            row=dict(page=p,following=n,widths=[len(left),len(right)],observed=observed,
                     space=negative,split=positive)
            rows.append(row)
            if negative[0] and positive[0]:
                matched.append(row)
        def fraction(rs):
            if not rs:
                return None
            return [[statistics.mean(r["observed"][j] for r in rs),
                     statistics.mean(r["space"][j+1]/r["space"][0] for r in rs),
                     statistics.mean(r["split"][j+1]/r["split"][0] for r in rs)] for j in range(2)]
        measures[g]=dict(n=len(rows),matched=len(matched),rates=fraction(matched),events=rows,
                         all_hits=[sum(r["observed"][j] for r in rows) for j in range(2)])
    groups=[g for g,d in measures.items() if d["rates"]]
    def summary(gs):
        if not gs:
            return None
        return [[statistics.mean(measures[g]["rates"][j][k] for g in gs) for k in range(3)] for j in range(2)]
    return dict(groups=measures,n=sum(v["n"] for v in measures.values()),matched=sum(v["matched"] for v in measures.values()),
                matched_groups=len(groups),rates=summary(groups),
                omissions={g:summary([h for h in groups if h!=g]) for g in groups},
                all_hits=[sum(m["all_hits"][j] for m in measures.values()) for j in range(2)])
