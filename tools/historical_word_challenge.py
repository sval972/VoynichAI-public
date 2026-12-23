"""Historical challenge scoring. Each list is evaluated separately; only anonymous inputs enter."""
import hashlib
import json
import sys
from pathlib import Path

from fullform_correspondence import assign, evaluate, learn
from seabor_calibration import profile

PIN = {"fullform_correspondence.py":"0d84cb7426cb967c31df8485bcc0b5a17fc9b9265d82424cf9f7b5198cb99263",
       "seabor_calibration.py":"1418dd32416d08fad75b7f2fd2532d0ce8d1fd135e64af23171056f197d62def"}
BASE_SCALE = 10**12


def verify_code(directory):
    for name, expected in PIN.items():
        if hashlib.sha256((directory/name).read_bytes()).hexdigest()!=expected:
            raise ValueError("Estimator source differs from the frozen pilot")


def triples(words):
    return {key:[seq[0],seq[(len(seq)-1)//2],seq[-1]] for key,seq in words.items()}


def baseline_cost(a,b,left,right,method):
    if method=="length":
        return BASE_SCALE*abs(len(a)-len(b))
    parts=[]
    for x,y in zip(a,b,strict=True):
        if x not in left or y not in right:
            parts.append(1.)
            continue
        f,p=left[x]
        g,q=right[y]
        diff=abs(f-g)
        if method=="position":
            diff=.5*diff+.25*sum(abs(i-j) for i,j in zip(p,q,strict=True))
        parts.append(diff)
    return round(round(sum(parts)/3,12)*BASE_SCALE)


def adjudicate(cost,left,right):
    total,match=assign(cost)
    forbid=1+sum(max(row) for row in cost)
    choices={}
    for i,j in enumerate(match):
        old=cost[i][j]
        cost[i][j]=forbid
        other,_=assign(cost)
        cost[i][j]=old
        choices[left[i]]=right[j] if other>total else None
    return {"loss":total/(len(left)*BASE_SCALE),"choices":choices}


def scores(data,phase="held"):
    result={}
    for p,panel in data.items():
        query=panel["lists"][panel["query"]]
        qwords=query[phase]
        if len(qwords)!=7: raise ValueError("The review covers seven-word offers only")
        qtriples=triples(qwords)
        qp=profile(triples(query["fit"]))
        result[p]={}
        for cand,parts in panel["lists"].items():
            if cand==panel["query"]: continue
            words=parts[phase]
            if len(words)!=7 or len(parts["fit"])!=len(query["fit"]): raise ValueError("Unequal offers")
            mapping=learn(list(query["fit"].values()),list(parts["fit"].values()))
            outputs={"full":evaluate(qwords,words,mapping)}
            cp=profile(triples(parts["fit"]))
            for name in ("length","frequency","position"):
                left,right=(qwords,words) if name=="length" else (qtriples,triples(words))
                matrix=[[baseline_cost(a,b,qp,cp,name) for b in right.values()] for a in left.values()]
                outputs[name]=adjudicate(matrix,list(left),list(right))
            result[p][cand]=outputs
    return result


def freeze_development_cutoffs(blind,key,published):
    dev=scores(blind,"dev")
    cut={m:min(dev[p][k["roles"][role]][m]["loss"] for p,k in key.items()
               for role in ("foil1","foil2","broken")) for m in ("full","length","frequency","position")}
    if cut["full"]!=published["full"]["strict_loss_cutoff"]:
        raise ValueError("Failed to replay the primary published cutoff")
    return cut


def validate(blind):
    if not isinstance(blind,dict) or not blind: raise ValueError("No anonymous panel")
    used=set()
    def take(values):
        names=set(values)
        if (names & used or any(not isinstance(x,str) or len(x)<24 or len(x)>128 or
                                 any(t not in "0123456789abcdef" for t in x) for x in names)):
            raise ValueError("Overlapping or malformed opaque IDs")
        used.update(names)
    take(blind)
    for panel in blind.values():
        if set(panel)!={"query","lists"} or len(panel["lists"])!=6 or panel["query"] not in panel["lists"]:
            raise ValueError("Malformed or extra panel metadata")
        take(panel["lists"])
        fit_size=len(panel["lists"][panel["query"]]["fit"])
        for parts in panel["lists"].values():
            if (set(parts)!={"fit","held"} or len(parts["held"])!=7 or
                    len(parts["fit"])!=fit_size or fit_size<1):
                raise ValueError("Malformed phases or pool sizes")
            alphabet=set()
            for words in parts.values():
                take(words)
                for seq in words.values():
                    if not isinstance(seq,list) or not seq: raise ValueError("Missing word")
                    alphabet.update(seq)
            take(alphabet)


def run_blind():
    # Standard-library startup, imports and source verification precede the closed-input calculation.
    # No files, child processes or network are used during inference.
    verify_code(Path(__file__).resolve().parent)
    def forbid_side_channels(event,args):
        if event=="open" or event.startswith(("os.","subprocess.","socket.","ctypes.","winreg.")):
            raise RuntimeError("Unexpected external operation in the masked estimator: "+event)
    sys.addaudithook(forbid_side_channels)
    data=json.load(sys.stdin)
    validate(data)
    print(json.dumps(scores(data),sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    run_blind()
