"""Re-express E2359 statistic 14 only on archived, known-answer control books."""
from collections import Counter,defaultdict
import gzip
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean
from src.statistics.campaign_books import observation, seed_for
from src.statistics.campaign_calibration import ROSTER,PANELS,calibrate,distances,assign


def count(rows):
    vocab = defaultdict(set)
    for r in rows:
        vocab[r["fold"]].update(r["words"])
    assert set(vocab)=={0,1}
    groups = defaultdict(Counter)
    for r in rows:
        counts=groups[r["group"]]
        for w in r["words"]:
            counts["words"]+=1
            if w not in vocab[1-r["fold"]]:
                counts["novel"]+=1
                counts["novel_junctions"]+=len(w)-1
    return groups


def fixtures():
    def sample(words):
        return count([dict(fold=0,group="a",words=["ab","c"]),
                      dict(fold=1,group="b",words=words)])["b"]
    for words,expected in ((["ab"],(0,0)),(["ab","abc"],(1,2)),(["z","zz","zzz"],(3,3))):
        c=sample(words)
        assert (c["novel"],c["novel_junctions"])==expected and c["words"]==len(words)


def prepare():
    root=Path("results/E2359/calibration_v1")
    out=Path("results/preparation/phase1/b2")
    out.mkdir(exist_ok=True,parents=True)
    slots={}
    truth={(r["family"],r["replicate"]):r["id"] for r in json.loads((root/"truth.json").read_bytes())}
    assert len(truth)==60 and len(set(truth.values()))==60
    def entry(stage,family,i):
        return root/stage/(truth[family,i] if stage=="challenge" else family+"_"+str(i))
    for stage,n in (("reference",4),("band",6),("challenge",10)):
        for family in ROSTER:
            for i in range(n):
                path=entry(stage,family,i)
                dest=out/(stage+"_"+path.name+".json")
                if dest.exists():
                    continue
                source=path/"known_book.json.gz"
                data=source.read_bytes()
                h=sha256(data).hexdigest()
                generation=json.loads((path/"generation.json").read_bytes())
                assert h==generation["sha256"] and generation["family"]==family
                book={(p,i):w for p,i,w in json.loads(gzip.decompress(data))}
                result={}
                for witness in ("IT","ZL"):
                    raw=(path/(witness+".json")).read_bytes()
                    old=json.loads(raw)
                    rows,_=observation(book,witness)
                    groups=count(rows)
                    assert len(rows)==old["lines"]
                    rates={}
                    totals=Counter()
                    for g,c in groups.items():
                        gain,junctions=old["group_sums"][g]["14"]
                        assert c["novel_junctions"]==junctions and (junctions or gain==0)
                        totals.update(c)
                        rates[g]=gain/c["words"]
                    assert totals["novel_junctions"]==old["predictive_support"]["14"]["events"]
                    for g in old["group_sums"].keys()-groups.keys():
                        assert old["group_sums"][g]["14"]==[0,0]
                    exposure = totals["words"]
                    result[witness]=dict(source=h,old_digest=sha256(raw).hexdigest(),old=old["statistics"]["14"],
                                words=exposure,novel=totals["novel"],junctions=totals["novel_junctions"],
                                joint=mean(rates.values()),conditional=old["statistics"]["14"],
                                omissions=[mean(v for g,v in rates.items() if seed_for("uncertainty",g)%4!=b)
                                           for b in range(4)])
                dest.write_text(json.dumps(result,sort_keys=True),encoding="utf8")
    for witness in ("IT","ZL"):
        panels={}
        raw_counts=defaultdict(list)
        for stage,n in (("reference",4),("band",6),("challenge",10)):
            panels[stage]={}
            for family in ROSTER:
                batch=[]
                panels[stage][family]=batch
                for i in range(n):
                    p=entry(stage,family,i)/(witness+".json")
                    original=p.read_bytes()
                    calc=json.loads((out/(stage+"_"+p.parent.name+".json")).read_bytes())[witness]
                    assert calc["old_digest"]==sha256(original).hexdigest()
                    r=json.loads(original)
                    r["statistics"]["14"]=calc["joint"]
                    for row,v in zip(r["omissions"],calc["omissions"],strict=True):
                        row["14"]=v
                    raw_counts[stage+"/"+family].append(calc)
                    batch.append({k:r[k] for k in ("statistics","omissions","openings","lines","groups","predictive_support")})
        calibrations={}
        for missing in (None,*ROSTER):
            ref={f:v for f,v in panels["reference"].items() if f!=missing}
            band={f:v for f,v in panels["band"].items() if f!=missing}
            calibrations[missing]=calibrate(ref,band,witness)
        tables={}
        for name,domains in PANELS.items():
            table=defaultdict(Counter)
            for family,batch in panels["challenge"].items():
                for sample in batch:
                    for present in (True,False):
                        scale,settings=calibrations[None if present else family]
                        offered={f:distances(sample,v,scale,domains,witness) for f,v in panels["reference"].items()
                                 if present or f!=family}
                        decision=assign(offered,settings[name])
                        status=decision["status"]
                        if status=="separated":
                            status="correct" if decision["accepted"]==[family] else "wrong"
                        table[family][("present_" if present else "absent_")+status]+=1
                        if not present and decision["accepted"]:
                            table[family]["absent_any_admission"]+=1
            tables[name]=table
        slots[witness]=dict(challenge=tables,support={k:dict(books=len(v),old_undefined=sum(r["old"] is None for r in v),
                              words=sum(r["words"] for r in v),novel=sum(r["novel"] for r in v),
                              novel_junctions=sum(r["junctions"] for r in v)) for k,v in raw_counts.items()})
    (out/"summary.json").write_text(json.dumps(slots,sort_keys=True,indent=2),encoding="utf8")
    print(json.dumps({w:v["challenge"]["full"] for w,v in slots.items()}))


if __name__=="__main__":
    fixtures()
    prepare()
