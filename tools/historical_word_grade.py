"""Grade already committed historical predictions with the custodian's discharged opaque key."""
from collections import Counter

OFFERS={"identity":("copy","foil1"),"genuine":("relative","foil1"),
        "unrelated":("foil2","foil1"),"broken":("broken","foil1")}
EXPECTED={"identity":"copy","genuine":"relative","unrelated":None,"broken":None}


def words(choices,answers,valid_role):
    counts=Counter(correct=0,wrong=0,abstain=0,missing=0,wrong_on_missing=0,abstain_on_missing=0)
    if set(choices)!=set(answers) or len(choices)!=7:
        raise ValueError("Every query needs a recorded first choice or tie")
    for item,response in choices.items():
        allowed=answers[item][valid_role] if valid_role else []
        if not allowed:
            counts["missing"]+=1
        outcome="abstain" if response is None else "correct" if response in allowed else "wrong"
        counts[outcome]+=1
        if not allowed and outcome!="correct": counts[outcome+"_on_missing"]+=1
    return dict(counts)


def grade(scores,key,cutoffs):
    if set(scores)!=set(key): raise ValueError("Panel mismatch")
    out={}
    for p,metadata in key.items():
        roles=metadata["roles"]
        records=metadata["answers"]
        if len(set(roles.values()))!=6 or set(scores[p])!={v for k,v in roles.items() if k!="query"}:
            raise ValueError("Candidate roles and outputs must be complete")
        out[p]={"block":metadata["block"],"methods":{}}
        for method,cut in cutoffs.items():
            candidates={role:scores[p][label][method] for role,label in roles.items() if role!="query"}
            conditional={role:words(candidates[role]["choices"],records,role) for role in ("copy","relative")}
            offers={}
            for name,pair in OFFERS.items():
                ranking=sorted((candidates[r]["loss"],r) for r in pair)
                best,role=ranking[0]
                expected=EXPECTED[name]
                winner=role if best<cut and best<ranking[1][0] else None
                result="abstain" if winner is None else "correct" if winner==expected else "wrong"
                if winner is None: decisions=dict.fromkeys(records)
                else: decisions=candidates[winner]["choices"]
                # For an abstaining genuine offer report which query counterparts were missing.
                valid_role=expected if winner is None or result=="correct" else None
                offers[name]={"list":result,"selected":winner,"words":words(decisions,records,valid_role)}
            out[p]["methods"][method]={"conditional":conditional,"offers":offers}
    return out


def decision(panel):
    """Per-block advancement rules. Descriptive panels receive only the component counts."""
    methods=panel["methods"]
    m=methods["full"]
    conditional=m["conditional"]["relative"]
    cmax=max(x["conditional"]["relative"]["correct"] for n,x in methods.items() if n!="full")
    true=m["offers"]["genuine"]
    def net(x):
        return x["correct"]-x["wrong"]
    bmax=max(net(x["offers"]["genuine"]["words"]) for n,x in methods.items() if n!="full")
    return {"identity":m["offers"]["identity"]["list"]=="correct" and m["conditional"]["copy"]["correct"]>=4,
            "conditional":conditional["correct"]>=max(3,cmax+2) and net(conditional)>0,
            "end_to_end":true["list"]=="correct" and true["words"]["correct"]>=3
                         and net(true["words"])>=max(1,bmax+2),
            "refusals":all(m["offers"][n]["list"]=="abstain" for n in ("broken","unrelated"))}
