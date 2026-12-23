"""Apply the frozen measurements only after the four anonymous recovery reports exist."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3

from src.corpus.ivtff import BASIC_EVA
from src.statistics.campaign_books import ROOT, records
from src.statistics.campaign_calibration import PANELS,ROSTER,assign,distances
from src.statistics.campaign_scoring import Comparison,decision
from src.statistics.marked_opener_returns import ordinary
from tools.campaign_calibration_run import OUT,READINGS,labeled,read
from tools.campaign_known_book import measure,save


def collect(db,manifest,layout,openings,witness):
    if witness not in READINGS:
        raise ValueError("Unregistered witness")
    allowed=[(g,p,r["split"]) for g,r in manifest.items() if r["split"] in ("train","validation") for p in r["pages"]]
    db.execute("CREATE TEMP TABLE requested(g,p,split,i,strict_line,opening,PRIMARY KEY(p,i))")
    by_page={p:(g,s) for g,p,s in allowed}
    strict={(r["page"],r["ordinal"]):r for r in layout if r["witness"]==witness}
    wanted={(r["page"],r["anchor"]+j) for r in openings if r["witness"]==witness for j in (1,2,3)}
    required=set(strict)|wanted
    for p,i in sorted(required):
        if p not in by_page:
            raise ValueError("Coordinate outside authorized development roster")
        g,s=by_page[p]
        db.execute("INSERT INTO requested VALUES(?,?,?,?,?,?)",(g,p,s,i,int((p,i) in strict),int((p,i) in wanted)))
    db.execute("CREATE TEMP TABLE eligible(g,p,split,PRIMARY KEY(g,p,split))")
    db.executemany("INSERT INTO eligible VALUES(?,?,?)",allowed)
    book={}
    # Indexed manifest join is first. No token payload from an out-of-scope group is returned.
    query="""SELECT l.record_json,q.strict_line,q.opening FROM eligible e JOIN loci l
             ON (l.folio_group,l.page,l.split)=(e.g,e.p,e.split) JOIN requested q
             ON (q.g,q.p,q.split,q.i)=(e.g,e.p,e.split,json_extract(l.record_json,'$.locus_number'))
             WHERE l.source_id=? AND l.locus_type IN ('P0','P1')"""
    for encoded,s,o in db.execute(query,(witness,)):
        r=json.loads(encoded)
        loc=r["page"],r["locus_number"]
        if not ordinary(r):
            continue
        if s:
            words=r["strict_tokens"]
            if not r["line_analysis_eligible"] or not words or len(words)!=strict[loc]["words"]:
                raise ValueError("Frozen complete-line support changed")
        else:
            words=[r["segments"][0]]
        if o:
            first=r["segments"][0]
            if (not BASIC_EVA.fullmatch(first) or "." in first or first!=words[0] or
                    r["boundaries"][:1] not in ([],["certain"]) or
                    set(r["flags"])&{"drawing_interruption","truncated"} or
                    any(c not in ("%","$") and not re.fullmatch(r"@[A-Z]=.",c) for c in r["inline_annotations"])):
                raise ValueError("Frozen opener support changed")
        if loc in book:
            raise ValueError("Ambiguous native coordinate")
        book[loc]=words
    if set(book)!=required:
        raise ValueError("Incomplete admissible observation")
    return book


def main():
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=(*READINGS,"compare"))
    action=p.parse_args().action
    recovery=read(OUT/"recovery.json")
    if any(len(recovery[w][panel]["cases"])!=60 for w in READINGS for panel in PANELS):
        raise ValueError("Four complete confusion reports are required")
    folder=ROOT/"results/E2359/native_v1"
    folder.mkdir(exist_ok=True)
    if action in READINGS:
        output=folder/(action+".json")
        if output.exists():
            raise ValueError("Retain previous native measurement")
        manifest=read(ROOT/"data/metadata/folio_split.json")
        if Counter(r["split"] for r in manifest.values())!={"train":47,"validation":28,"test":26}:
            raise ValueError("Unexpected authorization manifest")
        with sqlite3.connect((ROOT/"data/processed/corpus.sqlite3").as_uri()+"?mode=ro",uri=True) as db:
            book=collect(db,manifest,records("layout.jsonl"),records("opening_coordinates.jsonl"),action)
        result=measure(book,action)
        save(output,result)
        print(action,result["lines"],result["core_support"]["words"],result["openings"])
        return
    outcomes={}
    judgments={p:{} for p in PANELS}
    for w in READINGS:
        target=read(folder/(w+".json"))
        refs=labeled("reference",w)
        frozen=read(OUT/"thresholds.json")[w]["all"]
        scale={int(k):v for k,v in frozen["scale"].items()}
        outcomes[w]={}
        for panel,domains in PANELS.items():
            values={f:distances(target,refs[f],scale,domains,w) for f in ROSTER}
            assigned=assign(values,frozen["panels"][panel])
            passed=recovery[w][panel]["passed"]
            outcomes[w][panel]=dict(values=values,calibrated=passed,**assigned)
            judgments[panel][w]=Comparison(passed,assigned["status"]!="unsupported",
                         frozenset(assigned["adequate"]),frozenset(map(tuple,assigned["wins"])))
    save(folder/"evaluations.json",dict(comparisons=outcomes,
         decision=decision(ROSTER,judgments["full"],judgments["reduced"])))


if __name__=="__main__":
    main()
