"""Answer-blind r03 disclosures and revised controls using immutable forecasts."""
from collections import Counter
from random import Random
import json
from tools.bar_transfer_gate import OUT,uid,write,decide
from tools.menota_bar_transfer import TRAIN,BOOKS,observe,learn,context,forecast


def details(fit,cases,records):
    tables=learn(fit)
    saved={r["id"]:r for r in records}
    modes={p:uid(min(tables[(p,)],key=lambda s:(-tables[(p,)][s],s))) for p in ("internal","terminal")}
    rows={}
    for frame in cases:
        if frame in fit:
            continue
        r=saved[uid(frame)]
        pos,lft,rgt=context(frame)
        keys=((pos,lft,rgt),(pos,lft),(pos,),())
        key=next(k for k in keys if sum(tables[k].values())>=(5 if len(k)>1 else 1))
        a,b=map(uid,forecast(frame,tables))
        assert (a,b)==(r["local"],r["baseline"])
        kind=("agreement" if a==b else "internal_to_terminal" if pos=="internal" and a==modes["terminal"]
              else "terminal_to_internal" if pos=="terminal" and a==modes["internal"] else "other")
        rows[r["id"]]={"backoff":["global","position","left","both"][len(key)],
                       "cell":uid(key),"kind":kind}
    assert set(rows)==set(saved)
    counts=Counter(r["cell"] for r in rows.values() if r["kind"]!="agreement")
    return rows,dict(call_types=Counter(r["kind"] for r in rows.values()),cells=len(counts),
                     largest=max(counts.values()),disagreements=sum(counts.values()),
                     backoff=Counter(r["backoff"] for r in rows.values()))


def missing_plant(book,rows):
    # Independently permute the roster's calls within position, then hide misses
    # where the position comparator would gain most, up to 20% of all frames.
    rng=Random("E2362-R3:"+book)
    truth={}
    for pos in sorted({r["pos"] for r in rows}):
        group=[r for r in rows if r["pos"]==pos]
        shuffled=[r["local"] for r in group]
        rng.shuffle(shuffled)
        truth.update((r["id"],s) for r,s in zip(group,shuffled))
    misses=[r for r in rows if truth[r["id"]]!=r["local"]]
    rng.shuffle(misses)
    misses.sort(key=lambda r:truth[r["id"]]!=r["baseline"])
    for r in misses[:len(rows)//5]:
        truth[r["id"]]=None
    return [dict(r,truth=truth[r["id"]]) for r in rows]


def prepare():
    predictions=json.loads((OUT/"predictions.json").read_bytes())
    calibration=json.loads((OUT/"calibration_predictions.json").read_bytes())
    fit=observe(TRAIN,answers=True,parity=None)[1]
    odd=observe(TRAIN,answers=True,parity=1)[1]
    regions={}
    summaries={}
    regions["development"],summaries["development"]=details(odd,observe(TRAIN)[1],calibration)
    controls={}
    adverse={}
    for b,rows in predictions.items():
        regions[b],summaries[b]=details(fit,observe(b,parity=None)[1],rows)
        controls[b]={key:decide([dict(r,truth=r[key]) for r in rows]) for key in ("local","baseline")}
        adverse[b]=missing_plant(b,rows)
        controls[b]["adversarial_missing"]=decide(adverse[b])
        assert [controls[b][k]["decision"] for k in ("local","baseline")]==["support","clear_failure"]
        assert controls[b]["adversarial_missing"]["decision"]!="support"
    write(OUT/"calibration_v2.json",decide(calibration))
    write(OUT/"controls_v2.json",controls)
    write(OUT/"missing_controls.json",adverse)
    write(OUT/"row_contexts.json",regions)
    write(OUT/"composition.json",summaries)
    print(summaries)


if __name__=="__main__":
    prepare()
