"""Third-recording comparison of cross-line fragments on the same physical transitions."""
from collections import defaultdict
from hashlib import sha256
from statistics import mean
import re

from src.corpus import ivtff
from src.statistics.fsg_dictionary import normalize


def collect(ledger,split,audit):
    pages=defaultdict(dict)
    for r in ledger:
        p,loc=r["key"]
        g=r["group"]
        assert split[g]["split"]=="train" and p in split[g]["pages"]
        if g in ("f1","f116") or loc=="f111r.14":
            continue
        if r["disposition"]!="ACCEPT":
            continue
        raw=r["raw_source_lines"]
        assert sha256(raw.encode()).hexdigest()==r["raw_lines_sha256"]
        logical=list(ivtff.logical_lines(raw))
        assert len(logical)==1
        _,_,_,line=logical[0]
        m=ivtff.LOCUS.fullmatch(line)
        assert m and p==m["page"] and loc==p+"."+m["number"] and r["kind"]==m["kind"]
        if m["locator"] not in "@+*" or r["kind"] not in ("P0","P1"):
            continue
        original=m["text"].strip()
        ws=normalize(original,audit)
        assert ws is not None and ws[1:]==r["words"] and 3<=len(ws)<=64
        tags=ivtff.INLINE.findall(original)
        if any(c not in ("$","%") and not re.fullmatch(r"@[A-Z]=.",c) for c in tags):
            continue
        n=int(m["number"])
        assert n not in pages[g,p]
        pages[g,p][n]=(ws,tags,r["source_lines"])
    v=dict(words={},spaces={},seams={})
    for (g,p),lines in pages.items():
        for n,(ws,annotations,source) in lines.items():
            for i in range(1,len(ws)-1):
                k=(g,p,n,i,len(ws))
                v["words"][k]=ws[i]
                if i+2<len(ws):
                    v["spaces"][k]=(ws[i],ws[i+1])
            if n-1 in lines:
                prior,old_tags,old_source=lines[n-1]
                if old_source[-1]+1==source[0] and "$" not in old_tags and "%" not in annotations:
                    v["seams"][g,p,n]=(prior[-1],ws[0])
    return v


def matched(results):
    rosters={}
    for v,panel in results.items():
        rosters[v]={(g,r["page"],r["following"]):r for g,m in panel["groups"].items()
                    for r in m["events"] if r["space"][0] and r["split"][0]}
    common=sorted(set.intersection(*(set(r) for r in rosters.values())))
    groups=sorted({k[0] for k in common})
    rates={}
    for v,r in rosters.items():
        by_group={}
        for g in groups:
            events=[r[k] for k in common if k[0]==g]
            by_group[g]=[[mean(row["observed"][j] for row in events),
                          mean(row["space"][j+1]/row["space"][0] for row in events),
                          mean(row["split"][j+1]/row["split"][0] for row in events)] for j in (0,1)]
        def summary(kept):
            return [[mean(by_group[k][j][i] for k in kept) for i in range(3)] for j in (0,1)] if kept else None
        rates[v]=dict(by_group=by_group,overall=summary(groups),
                      omissions={g:summary([k for k in groups if k!=g]) for g in groups})
    return dict(transitions=common,groups=len(groups),n=len(common),rates=rates)
