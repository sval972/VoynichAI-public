"""Frozen E2389/E2392 address projection. Census mode only returns marginal counts."""
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import re

from tools.three_stock_bounds import units
from tools.three_stock_frame import frame,connection,pages

OLD=Path("results/E2389/frame.json")
LINES=Path("results/E2392/frame.json")
CENSUS=Path("results/feasibility/cycle_capacity_census.json")
PINS={OLD:"8c4cfd82812f75dfa73723a086ad321876ca19d8d4a7303ab3056a486e5cc4e9",
      LINES:"c1c8898ba3f6521af0fb285b09ebd5c63a7841e821492a3d6c62977b7ebb9ca2"}
WITS=("IT","ZL")


def certain_ranges(a,b):
    """Ranges of agreed complete words anchored at an intact line edge."""
    assert len(a)==len(b)
    n=len(a)
    start=0
    while start<n and a[start]==b[start]:start+=1
    if start==n:return [(0,n)]
    end=n
    while end>start and a[end-1]==b[end-1]:end-=1
    return [(i,j) for i,j in [(0,start),(end,n)] if j>i]


def clean(r):
    return (r["line_analysis_eligible"] and not r["line_analysis_exclusions"] and
            r["strict_tokens"]==r["segments"] and all(v=="certain" for v in r["boundaries"]) and
            all(t in ("%","$") or re.fullmatch("@[A-Z]=.",t) for t in r["inline_annotations"]))


def visit(emit):
    """Call emit for one enrolled word at a time, with physical segment identity."""
    for path,expected in PINS.items():
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError("Frame digest mismatch")
    old=json.loads(OLD.read_bytes())
    if json.loads(json.dumps(frame()))!=old:raise ValueError("Corpus binding mismatch")
    records=json.loads(LINES.read_bytes())["lines"]
    selected={k:r for k,r in records.items() if r["reason"]=="original enrollment"}
    assert len(selected)==640
    allow={page:(q,s,leaf,split) for q,s,leaf,page,split in pages()}
    stats=Counter()
    with connection() as db:
        for key,meta in sorted(selected.items()):
            page,loc=key.split("/")
            q,s,leaf,split=allow[page]
            rows=db.execute("SELECT source_id,record_json FROM loci WHERE page=? AND folio_group=? AND split=? AND locus_id=? AND source_id IN ('IT','ZL') AND locus_type IN ('P0','P1')",(page,leaf,split,loc)).fetchall()
            assert len(rows)==2
            rs={w:json.loads(raw) for w,raw in rows}
            if not all(clean(rs[w]) for w in WITS):
                stats["ineligible_annotation"]+=1
                continue
            a,b=(rs[w]["strict_tokens"] for w in WITS)
            assert [i for i,(x,y) in enumerate(zip(a,b,strict=True),1) if x==y]==meta["agreed_ranks_one_based"]
            jointly=certain_ranges(a,b)
            stats["eligible_lines"]+=1
            stats["joint_word_slots"]+=sum(j-i for i,j in jointly)
            stats["otherwise_agreed_interior_omitted"]+=meta["rank_agreements"]-sum(j-i for i,j in jointly)
            stats["disputed_slots"]+=len(a)-meta["rank_agreements"]
            for kind,ranges in [("joint",jointly),("witness",[(0,len(a))])]:
                for w in WITS:
                    for mode in ("raw","compound"):
                        for i,j in ranges:
                            segment=(key,i,j)
                            for word in rs[w]["strict_tokens"][i:j]:
                                emit((kind,w,mode),segment,(q,s),units(word,mode=="compound"))
    return stats


def census():
    freq=defaultdict(Counter)
    nwords=Counter()
    scopes=defaultdict(lambda:defaultdict(set))
    def emit(panel,segment,sheet,word):
        freq[panel].update(word)
        nwords[panel]+=1
        g=scopes[panel]
        g["stretches"].add(segment);g["lines"].add(segment[0]);g["sheets"].add(sheet)
    stats=visit(emit)
    panels={"/".join(p):dict(words=nwords[p],occurrences=c.total(),inventory=len(c),
                                symbols_with_at_least_ten=sum(n>=10 for n in c.values()),
                                mass_in_repeated_symbols=sum(n for n in c.values() if n>1),
                                **{k:len(v) for k,v in scopes[p].items()}) for p,c in freq.items()}
    return dict(exclusions=stats,panels=panels)


if __name__=="__main__":
    result=census()
    CENSUS.parent.mkdir(exist_ok=True,parents=True)
    raw=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    if CENSUS.exists():assert raw==CENSUS.read_bytes()
    else:CENSUS.write_bytes(raw)
    print(result)
