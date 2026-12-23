"""Replay published pilot decisions and test invariance without consulting a manuscript."""
import json
from collections import Counter
from pathlib import Path
from fullform_correspondence import predict
from seabor_calibration import digest, write_once

def load(path): return json.loads(path.read_bytes())

def audit():
    src=Path("tmp/fullform_20261130")
    dest=Path("results/feasibility/fullform_20261130")
    blind=load(src/"masked.json")
    truth=load(src/"key.json")
    frozen=load(dest/"predictions.json")
    decisions=load(dest/"grade.json")
    for panel in blind.values():
        for label,parts in panel["lists"].items():
            for words in parts.values():
                for handle,seq in words.items(): words[handle]=[digest("audit-recode",label,s) for s in seq]
    assert predict(blind)==frozen
    replay={}
    for p,data in frozen.items():
        key=truth[p]
        roles=key["roles"]
        scores=data["full"]["held"]
        out=decisions["full"]["panels"][key["query_name"]]
        for role in ("relative","copy"):
            pool=blind[p]["lists"][roles[role]]["held"]
            words=scores[roles[role]]["choices"]
            field=0 if role=="copy" else 1
            labels={key["words"][h][field] for h in pool}
            counts=Counter(total=len(words),available=sum(key["words"][h][field] in labels for h in words),
                           correct=0,wrong=0,abstain=0)
            assert len(words)==len(pool)==7
            for h,j in words.items():
                if j is None: counts["abstain"]+=1
                else:
                    assert j in pool
                    counts["correct" if key["words"][h][field]==key["words"][j][field] else "wrong"]+=1
            assert counts==out[role]
        for role_a,role_b,scenario in [("copy","foil1","identical"),("relative","foil1","related"),
                                       ("broken","foil1","broken"),("foil1","foil2","absent")]:
            eligible=[r for r,other in [(role_a,role_b),(role_b,role_a)]
                      if scores[roles[r]]["loss"] < scores[roles[other]]["loss"]
                      and all(scores[roles[r]]["loss"] < otherp["full"]["dev"][truth[pid]["roles"][r0]]["loss"]
                              for pid,otherp in frozen.items() for r0 in ("broken","foil1","foil2"))]
            assert (eligible or ["abstain"])==[out["choices"][scenario]]
        replay[key["query_name"]]=out["choices"]
    return {"independent_alphabet_recoding_identical":True,"held_positive_and_absence_replay":replay}

if __name__=="__main__":
    write_once(Path("results/feasibility/fullform_20261130/audit.json"),audit())
