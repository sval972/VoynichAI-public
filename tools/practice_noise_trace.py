"""Retrospective on the eight completed noisy blocks. No alternative floors or draws."""
from collections import Counter
import json
from pathlib import Path
import sys

from tools import practice_sign_loss as n
from tools.monitored_study_pass import run

DEST=Path("results/preparation/phase1/practice_noise_trace")


def read(path):
    return json.loads(path.read_bytes())


def replay(block):
    expected=read(n.OUT/f"{block}.json")
    evidence=[]
    original=n.reader
    def observed(raw,menu,first,grade,models):
        calls,options,seen,pred=original(raw,menu,first,grade,models)
        record=[]
        for j,call in enumerate(calls):
            high=max(r[j][1] for r in options.values())
            top=[m for m,r in options.items() if r[j][1]==high]
            winner=top[0] if len(top)==1 and not options[top[0]][j][2] else None
            scores={m:n.c.score(n.c.np.asarray(r[j][0])[first],models[m][1]) for m,r in options.items()}
            floor_fail=winner is not None and scores[winner]<models[winner][2]
            margin_fail=winner is not None and any(scores[winner]-s<=.05 for m,s in scores.items() if m!=winner)
            n.need(call==(winner if winner and not floor_fail and not margin_fail else None))
            record.append(dict(winner=winner,floor_failed=floor_fail,margin_failed=margin_fail))
        evidence.append(record)
        return calls,options,seen,pred
    n.reader=observed
    try:
        result=n.measure(block)
    finally:
        n.reader=original
    n.need(result==expected and len(evidence)==len(expected["rows"])==32)
    return dict(original_sha256=n.prior.digest(n.OUT/f"{block}.json"),verified_rows=32,
                offer_traces=[dict(author=r["author"],arm=r["arm"],trial=r["trial"],methods=e)
                              for r,e in zip(result["rows"],evidence,strict=True)])


def reason(row,method,j):
    if method["winner"] is None:
        return "prefix tie"
    if row["arm"]=="full" and method["winner"]!=row["language"]:
        return "wrong prefix winner"
    if row["calls"][j]:
        return "admitted"
    if method["floor_failed"] and method["margin_failed"]:
        return "both"
    if method["floor_failed"]:
        return "floor alone"
    n.need(method["margin_failed"])
    return "margin alone"


def summary():
    counts={}
    tables=[]
    for i in range(1,9):
        trace=read(DEST/f"{i}.json")
        n.need((DEST/f"{i}.resources.json").exists() and trace["original_sha256"]==n.prior.digest(n.OUT/f"{i}.json"))
        rs=read(n.OUT/f"{i}.json")["rows"]
        for a in ("Guizot","Sallust"):
            rr=[r for r in rs if r["author"]==a and r["arm"]=="full"]
            tables.append(dict(block=i,author=a,ceiling=sum(r["forced_true_language"][0][0]>=116 for r in rr),
                actual=sum(bool(r["calls"][0]) for r in rr),frequency_ceiling=sum(r["forced_true_language"][1][0]>=116 for r in rr),
                frequency_calls=sum(bool(r["calls"][1]) for r in rr)))
        for r,e in zip(rs,trace["offer_traces"],strict=True):
            n.need(all(r[k]==e[k] for k in ("author","arm","trial")))
            for j,m in enumerate(e["methods"]):
                label=reason(r,m,j)
                for group in [r["arm"],"genuine" if r["arm"]=="full" else "adverse"]:
                    counts.setdefault(n.prior.METHODS[j]+"/"+group,Counter())[label]+=1
                if r["arm"]=="full":
                    ok=r["forced_true_language"][j][0]>=116
                    counts.setdefault(n.prior.METHODS[j]+"/genuine_at_least_116="+str(ok),Counter())[label]+=1
    n.need(sum(counts["trigram/genuine"].values())==64 and sum(counts["trigram/adverse"].values())==192)
    return dict(tables=tables,by_reason=counts)


if __name__=="__main__":
    n.prior.verify_inputs()
    n.need(all(n.prior.digest(Path(k))==v for k,v in n.c.load(Path("experiments/practice_noise_pins.json")).items()))
    m=sys.argv[1]
    n.need(m in [str(i) for i in range(1,9)]+["summary"])
    DEST.mkdir(parents=True,exist_ok=True)
    run(DEST,m,summary if m=="summary" else lambda:replay(int(m)),cpu_cap=90,memory_cap=256*1024**2)

