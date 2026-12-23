"""Independent aggregate replay from the committed opaque calls and private bridge only."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from math import isfinite


def replay(folder,reported,*,expected_slots,paired=None):
    seal=json.loads((folder/"commitment.json").read_bytes())
    def read(n):
        raw=(folder/(n+".json")).read_bytes()
        assert sha256(raw).hexdigest()==seal[n]
        return json.loads(raw)
    cs,js=read("calls"),read("bridge")
    assert set(cs)==set(js) and len(cs)==seal["rows"]
    groups=defaultdict(dict)
    for ident in sorted(cs):
        c,j=cs[ident],js[ident]
        options=j["candidates"];ev=c["evidence"]
        status=c["status"]
        if status=="unassessable":
            assert c["reason"] and not ev and not c["accepted"]
            answers=[]
        else:
            assert set(options)==set(ev) and c["reason"] is None
            margin=c["margin"];assert isfinite(margin) and margin>=.1
            for a,r in ev.items():
                assert len(r["scores"])==5 and all(isfinite(x) and x>=0 for x in [r["band"],*r["scores"]])
                assert r["setting"] in j["settings"][a]
            def beats(a,b):
                return min(y-x for x,y in zip(ev[a]["scores"],ev[b]["scores"],strict=True))>margin
            adequate=[a for a in options if all(v<=ev[a]["band"] for v in ev[a]["scores"])]
            leaders=[a for a in adequate if all(a==b or beats(a,b) for b in options)]
            undominated=[a for a in adequate if all(not beats(b,a) for b in options if b!=a)]
            answers=leaders if leaders else undominated if len(undominated)>1 else []
            expected="separated" if leaders else "tie" if answers else "refusal"
            assert sorted(answers)==sorted(c["accepted"]) and expected==status
        preds=sorted(options[a] for a in answers)
        if status=="separated":status="correct" if preds==[j["truth"]] else "wrong"
        key="/".join(j[x] for x in ("work","truth","witness","version","panel","method"))
        loc=(j["index"],j["arm"])
        assert loc not in groups[key]
        f=next((a for a in ev if options[a]==j["truth"]),None)
        groups[key][loc]=(status,preds,j["book"],None if f is None else j["settings"][f][ev[f]["setting"]],
                          j["truth_setting"],set(options.values()))
    assert set(groups)==set(reported)
    for key,obs in groups.items():
        result=reported[key]
        work,truth,*_=key.split("/")
        arms={"deletion"} if truth=="delete" else {"full","true_absent","wrong_absent"}
        assert set(obs)=={(i,arm) for i in expected_slots for arm in arms}
        by={arm:Counter(obs[i,arm][0] for i in expected_slots) for arm in arms}
        assert by==result["counts"]
        if truth!="delete":
            wrong=[]
            for i in expected_slots:
                full=obs[i,"full"]
                assert full[2]==obs[i,"true_absent"][2]==obs[i,"wrong_absent"][2]
                assert full[5]-obs[i,"true_absent"][5]=={truth}
                assert len(obs[i,"wrong_absent"][5])==len(full[5])-1 and truth in obs[i,"wrong_absent"][5]
                lost,=full[5]-obs[i,"wrong_absent"][5];wrong.append(lost)
            if len(expected_slots)==10:
                assert sorted(Counter(wrong).values())==[2]*5 and len(set(wrong[:5]))==len(set(wrong[5:]))==5
        cases=defaultdict(set)
        for k,(s,p,h,setting,actual,offered) in obs.items():
            if h is not None:cases[h,k[1],tuple(sorted(offered))].add((s,tuple(p)))
        assert {(h,a,tuple(o)):{(s,tuple(p)) for s,p in v} for h,a,o,v in result["distinct_cases"]}==cases
        nh=len({key[0] for key in cases})
        absent=by.get("true_absent",{})
        false=absent.get("tie",0)+absent.get("wrong",0)
        complete=len(expected_slots)==10 and sum(absent.values())==10 and "unassessable" not in absent
        passed=complete and false<=1 and by.get("full",{}).get("correct",0)>=8
        assert (nh,false,complete,passed,passed and nh==10)==tuple(result[f] for f in
              ("distinct_books","false_absent","all_ten_absent_assessed","slot_mark","distinct_book_mark"))
        for arm in arms:
            for label,part in (("first_five",[i for i in expected_slots if i<5]),
                               ("second_five",[i for i in expected_slots if i>=5])):
                assert Counter(obs[i,arm][0] for i in part)==result["default_and_alternate"][arm][label]
        assert len(result["slots"])==len(obs)
        for r in result["slots"]:
            assert r["offered"]==sorted(obs[r["i"],r["arm"]][5])
            assert (r["status"],r["accepted"],r["book"],r["selected"],r["truth_setting"])==obs[r["i"],r["arm"]][:5]
    if paired is not None:
        compare={}
        for key,left in groups.items():
            head,method=key.rsplit("/",1)
            if method!="fixed":continue
            right=groups[head+"/fitted"]
            changes=defaultdict(Counter);triplets=defaultdict(Counter)
            for i,a in left:
                assert left[i,a][2]==right[i,a][2] and left[i,a][5]==right[i,a][5]
                changes[a][left[i,a][0]+" to "+right[i,a][0]]+=1
                if a=="full":
                    for m,grp in (("fixed",left),("fitted",right)):
                        triplets[m][" / ".join(grp[i,x][0] for x in ("full","wrong_absent","true_absent"))]+=1
            compare[head]=dict(reader_changes=changes,full_wrong_true_omission=triplets)
        assert compare==paired
    return dict(offers=len(cs),cells=len(groups),verified=True)
