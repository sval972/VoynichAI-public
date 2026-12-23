"""Independent arithmetic from disk after exact algorithm replay. No producer calls."""
from hashlib import sha256
from itertools import combinations
from math import log, perm
from random import Random
import json

VIEWS = ("IT","ZL")
CUT = log(20)
ARMS = ("full","cycle","wrong_only","shuffled","switched","outside")


def indices(view):
    # IT repeats source position 97 and discards 143; starts are supplied per line.
    ix=list(range(144))
    if view=="IT":
        ix=ix[:98]+[97]+ix[98:143]
    starts=(0,25,53,98,120)
    return ix,[j for j in ix if j not in starts and j-1 not in starts]


DOMAIN="VoynichAI-Seneca-cycle-v1"


def packet(label,arm,purpose):
    raw=json.dumps([DOMAIN,label,arm,purpose],separators=(",",":")).encode()
    return sha256(raw).hexdigest()


def check_draw(name,secret,offer):
    arm=secret["arm"]
    label=secret["source"]+str(secret["index"])
    def seed(tag,task):
        return Random(int(packet(label,tag,task),16))
    assert name==packet(label,arm,"opaque")
    alpha=list(range(26))
    seed("shared","alphabet").shuffle(alpha)
    assert alpha==secret["alphabet"]
    menu=["F"] if arm=="wrong_only" else ["L","F"]
    seed("full" if arm=="cycle" else arm,"menu").shuffle(menu)
    assert menu==offer["menu"]
    flip=list(range(26))
    if arm=="switched":
        rng=seed(arm,"derangement")
        while any(x==y for x,y in enumerate(flip)):
            rng.shuffle(flip)
    assert flip==secret["permutation"]
    parts=secret["plain"]
    assert list(map(len,parts))==[480,144,144]
    cipher=[[alpha[x] if not j else flip[alpha[x]] for x in part] for j,part in enumerate(parts)]
    if arm=="cycle":
        slots=[cipher[2][i] for i in indices("ZL")[1]]
        leaders=sorted(set(slots),key=lambda h:(-slots.count(h),slots.index(h)))[:3]
        assert len(leaders)==3
        cipher[2]=[leaders[(leaders.index(x)+1)%3] if x in leaders else x for x in cipher[2]]
    assert cipher==offer["blocks"]


def audit_decision(offer,record):
    suffix=offer["blocks"][2]
    events={v:[suffix[j] for j in indices(v)[1]] for v in VIEWS}
    eligible=[(a,b) for a,b in combinations(range(26),2)
              if all(sum(x==a or x==b for x in events[v])>=29 for v in VIEWS)]
    assert record["pairs"]==[list(p) for p in eligible]
    views={}
    for v in VIEWS:
        adm=record["admissions"][v]
        best={l:record["high"][v][l] for l in offer["menu"]}
        leaders=[l for l in best if best[l]==max(best.values())]
        top=leaders[0]
        margins=[adm["scores"][top]-adm["scores"][l] for l in best if l!=top]
        call=top if (len(leaders)==1 and min(margins,default=1)>.05
                     and adm["scores"][top]>=adm["floors"][top]) else None
        assert call==adm["call"] and leaders==adm["leaders"]
        raw=record["baselines"][v]
        assert len(raw["predictions"])==144
        prefix=set(offer["blocks"][0])
        remaining=26-len(prefix)
        def size(s):
            n=perm(remaining,len(set(s)-prefix))
            assert n<=100000
            return n
        assert adm["counts"]=={m:size(offer["blocks"][1]) for m in ("L","F")}
        rows=record["rows"][v]
        if call is None:
            assert not rows and raw["predictions"]==[None]*144 and not raw["base"]
            views[v]=dict(call=None,base=False,minimum=None,certificate=False)
            continue
        ix=indices(v)[0]
        target=[suffix[j] for j in ix]
        assert raw["counts"]=={m:size(target) for m in ("L","F")}
        assert [tuple(row[:2]) for row in rows]==eligible
        gaps=[]
        for a,b,value,count in rows:
            assert count==size([b if x==a else a if x==b else x for x in target])
            gaps.append(raw["model"]-value)
        diff=[raw["model"]-x for x in raw["rivals"]]
        assert len(diff)==4 and raw["margins"]==diff
        base=all(x>=CUT for x in diff)
        assert raw["base"]==base
        views[v]=dict(call=call,base=base,minimum=min(gaps,default=None),
                      certificate=base and bool(gaps) and all(x>=CUT for x in gaps))
    joined=views["IT"]["call"] in ("L","F") and views["IT"]["call"]==views["ZL"]["call"]
    decision=dict(views=views,admitted=joined,pairs=len(eligible),
                  base=joined and all(x["base"] for x in views.values()),
                  certificate=joined and all(x["certificate"] for x in views.values()))
    assert decision==record["decision"]
    return decision


def grade(offers,records,gold):
    assert len(offers)==72 and offers.keys()==records.keys()==gold.keys()
    by_role={(s["arm"],s["index"]):h for h,s in gold.items()}
    assert set(by_role)=={(a,i) for a in ARMS for i in range(1,13)}
    checked={h:audit_decision(offers[h],records[h]) for h in offers}
    out=[]
    for (arm,i),h in sorted(by_role.items()):
        secret=gold[h]
        assert secret["source"]==("I" if arm=="outside" else "L")
        check_draw(h,secret,offers[h])
        row=dict(arm=arm,index=i,**checked[h])
        if arm!="outside":
            genuine=by_role["full",i]
            actual=gold[genuine]
            assert actual["location"]==secret["location"]
            expected=[x[:] for x in actual["plain"]]
            if arm=="shuffled":
                rng=Random(int(packet("L"+str(i),arm,"positions"),16))
                for block in expected:
                    rng.shuffle(block)
            assert expected==secret["plain"]
        if arm=="cycle":
            assert offers[h]["blocks"][:2]==offers[genuine]["blocks"][:2]
            assert records[h]["admissions"]==records[genuine]["admissions"]
            left,right=offers[h]["blocks"][2],offers[genuine]["blocks"][2]
            row["changed"]={v:sum(left[j]!=right[j] for j in indices(v)[1]) for v in VIEWS}
            row["material"]=min(row["changed"].values())>=29
            row["paired"]=row["material"] and checked[genuine]["certificate"]
        for v in VIEWS:
            truth=[secret["plain"][2][j] for j in indices(v)[0]]
            pred=records[h]["baselines"][v]["predictions"]
            exact=sum(x==y for x,y in zip(pred,truth,strict=True))
            abstain=pred.count(None)
            row["views"][v].update(exact=exact,wrong=144-exact-abstain,abstain=abstain)
        row["accurate"]=all(c["call"]=="L" and c["exact"]>=116 for c in row["views"].values())
        out.append(row)
    return summarize(out)


def summarize(rows):
    real=[r for r in rows if r["arm"]=="full"]
    cycles=[r for r in rows if r["arm"]=="cycle"]
    negatives=[r for r in rows if r["arm"] not in ("full","cycle")]
    assert (len(real),len(cycles),len(negatives))==(12,12,48)
    results=dict(certified=sum(r["certificate"] for r in real),
                 base=sum(r["base"] for r in real),
                 inaccurate=sum(r["certificate"] and not r["accurate"] for r in real),
                 false_certificates=sum(r["certificate"] for r in cycles+negatives),
                 negative_admissions=sum(r["admitted"] for r in negatives),
                 material=sum(r["material"] for r in cycles),
                 materially_paired=sum(r["paired"] for r in cycles),
                 material_base=sum(r["material"] and r["base"] for r in cycles),
                 paired_base=sum(r["paired"] and r["base"] for r in cycles),
                 paired_base_blocked=sum(r["paired"] and r["base"] and not r["certificate"] for r in cycles),
                 admitted_genuine=sum(r["admitted"] for r in real),
                 inaccurate_admitted=sum(r["admitted"] and not r["accurate"] for r in real))
    if results["inaccurate"] or results["false_certificates"]:
        outcome="end candidate"
    elif results["certified"]<9 or results["materially_paired"]<9 or results["negative_admissions"]:
        outcome="park"
    else:
        outcome="consider multi-author replication"
    return dict(rows=rows,summary=results,outcome=outcome)

