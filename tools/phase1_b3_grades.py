"""Join private grades only after the calls and the decision evidence have been sealed."""
from collections import Counter,defaultdict
from hashlib import sha256
import json

AXES=("work","truth","witness","version","panel","method")
STATUSES=("correct","wrong","tie","refusal","unassessable")


def load_sealed(folder):
    seal=json.loads((folder/"commitment.json").read_bytes())
    data=[]
    for n in ("calls","bridge"):
        raw=(folder/(n+".json")).read_bytes()
        assert sha256(raw).hexdigest()==seal[n]
        data.append(json.loads(raw))
    assert set(data[0])==set(data[1]) and len(data[0])==seal["rows"]
    return data


def grade(folder):
    calls,joins=load_sealed(folder)
    groups=defaultdict(list)
    for ident,c in calls.items():
        j=joins[ident]
        pred=sorted(j["candidates"][k] for k in c["accepted"])
        status=c["status"]
        if status=="separated":status="correct" if pred==[j["truth"]] else "wrong"
        assert status in STATUSES
        chosen=c["evidence"].get(next((k for k,f in j["candidates"].items() if f==j["truth"]),None))
        true_key=next((k for k,f in j["candidates"].items() if f==j["truth"]),None)
        selected=j["settings"][true_key][chosen["setting"]] if chosen else None
        groups[tuple(j[a] for a in AXES)].append(dict(i=j["index"],arm=j["arm"],book=j["book"],
            status=status,accepted=pred,offered=sorted(j["candidates"].values()),truth_setting=j["truth_setting"],selected=selected))
    result={}
    for k,rows in groups.items():
        per={arm:Counter(r["status"] for r in rows if r["arm"]==arm) for arm in {r["arm"] for r in rows}}
        hashes={r["book"] for r in rows if r["book"] is not None}
        full=per.get("full",Counter());absent=per.get("true_absent",Counter())
        false=absent["wrong"]+absent["tie"]
        eligible=sum(absent.values())==10 and absent["unassessable"]==0
        distinct={}
        for r in rows:
            if r["book"] is not None:
                distinct.setdefault((r["book"],r["arm"],tuple(r["offered"])),set()).add((r["status"],tuple(r["accepted"])))
        result["/".join(k)]=dict(counts=per,distinct_books=len(hashes),false_absent=false,all_ten_absent_assessed=eligible,
            slot_mark=full["correct"]>=8 and eligible and false<=1,
            distinct_book_mark=full["correct"]>=8 and eligible and false<=1 and len(hashes)==10,
            distinct_cases=[(a,b,c,sorted(x)) for (a,b,c),x in sorted(distinct.items())],
            default_and_alternate={arm:{part:dict(Counter(r["status"] for r in rows if r["arm"]==arm and
                (r["i"]<5)==(part=="first_five"))) for part in ("first_five","second_five")} for arm in per},
            slots=sorted(rows,key=lambda r:(r["i"],r["arm"])))
    return result


def paired(result):
    """Counts use the same challenge book and index across both readers and all offers."""
    output={}
    for key,v in result.items():
        prefix,method=key.rsplit("/",1)
        if method!="fitted":continue
        fixed={(r["i"],r["arm"]):r for r in result[prefix+"/fixed"]["slots"]}
        rows={(r["i"],r["arm"]):r for r in v["slots"]}
        moves=defaultdict(Counter);offers=defaultdict(Counter)
        for (i,arm),r in rows.items():
            s=fixed[i,arm]
            assert (s["book"],s["offered"])==(r["book"],r["offered"])
            moves[arm][s["status"]+" to "+r["status"]]+=1
            if arm=="true_absent":
                for tag,table in (("fixed",fixed),("fitted",rows)):
                    offers[tag][" / ".join(table[i,a]["status"] for a in ("full","wrong_absent","true_absent"))]+=1
        output[prefix]=dict(reader_changes=moves,full_wrong_true_omission=offers)
    return output
