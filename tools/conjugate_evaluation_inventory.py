"""Table 5 physical sheets, original development split and page metadata only."""
from collections import Counter, defaultdict
from functools import lru_cache
import json
import re

if __package__:
    from .allen_page_snapshot import OUT, SOURCE, pages
else:
    from allen_page_snapshot import OUT, SOURCE, pages

# Nested physical folio spans printed in Layfield & Davis Table 5, including gaps.
SPANS = {**{q:(8*q-7,8*q) for q in range(1,8)},8:(57,66),9:(67,68),10:(69,70),
         11:(71,72),12:(73,74),13:(75,84),14:(85,86),15:(87,90),16:(91,92),
         17:(93,96),18:(97,98),19:(99,102),20:(103,116)}


def exclusive(trials):
    """Largest number using disjoint physical sheets (including sheets supplying wrong leaves)."""
    by_quire=defaultdict(set)
    for q,sheet,wrong_sheet in trials:
        by_quire[q].add(tuple(sorted((sheet,wrong_sheet))))
    def pack(edges):
        @lru_cache(None)
        def best(i,used):
            if i==len(edges):
                return 0
            edge=frozenset(edges[i])
            skip=best(i+1,used)
            return skip if used & edge else max(skip,1+best(i+1,used|edge))
        return best(0,frozenset())
    return {q:pack(sorted(edges)) for q,edges in sorted(by_quire.items())}


def run():
    allowed=pages()
    leaves=defaultdict(set)
    splits={}
    for r in json.loads((SOURCE/"index.json").read_bytes())["pages"]:
        p=r["page"]
        if p in allowed:
            n=int(re.match(r"f(\d+)",p)[1])
            leaves[n].add((r["hand"],r["language"],r["section"]))
            splits[n]=allowed[p][1]
    def label(n):
        if len(leaves[n])==1:
            row=next(iter(leaves[n]))
            if row[0] in {"1","2","3","4","5"} and row[1] in {"A","B"} and row[2] not in {"","@"}:
                return row
        return None
    records=[]
    one=Counter()
    for q,(first,last) in SPANS.items():
        for a in range(first,(last+first)//2+1):
            b=first+last-a
            present=[n for n in (a,b) if n in splits]
            one[len(present)]+=1
            if len(present)!=2:
                continue
            record=dict(quire=q,leaves=[a,b],split=[splits[a],splits[b]],
                        metadata=[sorted(leaves[a]),sorted(leaves[b])],wrong=[])
            records.append(record)
            if label(a) is None or label(a)!=label(b):
                record["exclusion"]="incomplete/mixed/differing leaf strata"
                continue
            for query,mate in ((a,b),(b,a)):
                for wrong in range(first,last+1):
                    if wrong in (a,b) or wrong not in splits or splits[mate]!=splits[wrong] or label(wrong)!=label(mate):
                        continue
                    delta=abs(abs(query-wrong)-abs(query-mate))
                    if delta<=1:
                        record["wrong"].append(dict(query=query,mate=mate,foil=wrong,delta=delta,
                            same_direction=(wrong-query)*(mate-query)>0))
    summary={}
    for mode in ("all","VAL_query_TRAIN_mate"):
        for band in (0,1):
            for orientation in ("either","same"):
                trials=[]
                eligible=set()
                options=set()
                anchors=set()
                for row in records:
                    q=row["quire"]
                    first,last=SPANS[q]
                    for w in row["wrong"]:
                        query,mate,foil=w["query"],w["mate"],w["foil"]
                        if (mode=="VAL_query_TRAIN_mate" and (splits[query],splits[mate])!=("validation","train")
                            or w["delta"]>band or orientation=="same" and not w["same_direction"]):
                            continue
                        sheet=min(query,mate)
                        trials.append((q,sheet,min(foil,first+last-foil)))
                        eligible.add((q,sheet))
                        options.add(tuple(sorted((query,foil))))
                        anchors.add(query)
                packing=exclusive(trials)
                summary[f"{mode}/delta<={band}/{orientation}"]=dict(offers=len(trials),
                          distinct_wrong_pairs=len(options),anchors=len(anchors),true_sheets=len(eligible),
                          quires=len(packing),disjoint_sheet_trials=sum(packing.values()),packing=packing)
    return dict(slot_counts=one,split_combinations=dict(Counter("/".join(sorted(r["split"])) for r in records)),
                homogeneous_complete=sum("exclusion" not in r for r in records),summary=summary,roster=records)

if __name__=="__main__":
    result=run()
    (OUT/"sheet_roster.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result["slot_counts"],result["split_combinations"],result["homogeneous_complete"])
    for k,v in result["summary"].items():
        print(k,list(v.values())[:-1])
