"""Anonymous full-form correspondence pilot. Inference has no access to source labels."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from seabor_calibration import predict as retired_predict, write_once


def assign(cost):
    """Minimum-cost square assignment by shortest augmenting paths, with integer potentials."""
    n=len(cost)
    assert n and all(len(row)==n for row in cost)
    u,v,owner,previous=([0]*(n+1) for _ in range(4))
    for row in range(1,n+1):
        owner[0]=row
        j=0
        slack=[float("inf")]*(n+1)
        used=set()
        while True:
            used.add(j)
            i=owner[j]
            for col in range(1,n+1):
                if col in used: continue
                reduced=cost[i-1][col-1]-u[i]-v[col]
                if reduced<slack[col]:
                    slack[col],previous[col]=reduced,j
            delta,jnew=min((slack[col],col) for col in range(1,n+1) if col not in used)
            for col in used:
                u[owner[col]]+=delta
                v[col]-=delta
            for col in range(1,n+1):
                if col not in used: slack[col]-=delta
            j=jnew
            if owner[j]==0: break
        while j:
            last=previous[j]
            owner[j]=owner[last]
            j=last
    indices=[0]*n
    for col in range(1,n+1): indices[owner[col]-1]=col-1
    return sum(cost[i][j] for i,j in enumerate(indices)), indices


def align(a,b,mapping,trace=False):
    d=[list(range(len(b)+1))]
    for i,x in enumerate(a,1):
        row=[i]
        for j,y in enumerate(b,1):
            row.append(min(d[-1][j-1]+(mapping.get(x)!=y),row[-1]+1,d[-1][j]+1))
        d.append(row)
    if not trace:
        return round(1_000_000*d[-1][-1]/max(len(a),len(b)))
    i,j=len(a),len(b)
    pairs=[]
    while i or j:
        if i and j and d[i][j]==d[i-1][j-1]+(mapping.get(a[i-1])!=b[j-1]):
            pairs.append((a[i-1],b[j-1]))
            i-=1
            j-=1
        elif i and d[i][j]==d[i-1][j]+1: i-=1
        else: j-=1
    return pairs


def signatures(words):
    features=defaultdict(Counter)
    for seq in words:
        for i,x in enumerate(seq):
            features[x][len(seq),i]+=1
    return features


def learn(left,right):
    p,q=signatures(left),signatures(right)
    a,b=list(p),list(q)
    size=max(len(a),len(b))
    prior={(x,y):round(1000*sum((p[x]&q[y]).values())/sum((p[x]|q[y]).values())) for x in a for y in b}
    votes=Counter()
    for iteration in range(4):
        costs=[[0]*size for _ in range(size)]
        for i,x in enumerate(a):
            for j,y in enumerate(b): costs[i][j]=-prior[x,y]-2000*votes[x,y]
        _,order=assign(costs)
        mapping={x:b[j] for x,j in zip(a,order) if j<len(b) and (prior[x,b[j]] or votes[x,b[j]])}
        if iteration<3:
            _,pairs=assign([[align(w,z,mapping) for z in right] for w in left])
            votes=Counter(pair for i,j in enumerate(pairs) for pair in align(left[i],right[j],mapping,True))
    return mapping


def evaluate(left,right,mapping):
    keys=list(right)
    costs=[[align(w,z,mapping) for z in right.values()] for w in left.values()]
    total,order=assign(costs)
    choices={}
    for i,(h,j) in enumerate(zip(left,order,strict=True)):
        old=costs[i][j]
        costs[i][j]=10**10
        other,_=assign(costs)
        costs[i][j]=old
        choices[h]=keys[j] if other>total else None
    return {"loss":total/(len(left)*1_000_000),"choices":choices}


def predict(blind):
    baseline_input={}
    lengths={}
    for panel,data in blind.items():
        lists=data["lists"]
        baseline_input[panel]={"query":data["query"],"lists":{
            label:{phase:{h:[seq[0],seq[(len(seq)-1)//2],seq[-1]] for h,seq in words.items()}
                   for phase,words in parts.items()} for label,parts in lists.items()}}
        lengths[panel]={h:len(w) for parts in lists.values() for words in parts.values() for h,w in words.items()}
    retired=retired_predict(baseline_input,lengths)
    out={}
    for panel,data in blind.items():
        query=data["lists"][data["query"]]
        full={"dev":{}, "held":{}}
        for label,parts in data["lists"].items():
            if label==data["query"]: continue
            mapping=learn(list(query["fit"].values()),list(parts["fit"].values()))
            for phase in full: full[phase][label]=evaluate(query[phase],parts[phase],mapping)
        out[panel]={method:retired[panel][method] for method in ("frequency","position","length")}
        out[panel]["full"]=full
    return out


def grade(scores,keys):
    answer={}
    for method in ("full","position","frequency","length"):
        cut=min(scores[p][method]["dev"][key["roles"][role]]["loss"]
                for p,key in keys.items() for role in ("broken","foil1","foil2"))
        panels={}
        for panel,key in keys.items():
            r=key["roles"]
            vals=scores[panel][method]["held"]
            def decision(roles):
                ranked=sorted((vals[r[x]]["loss"],x) for x in roles)
                return ranked[0][1] if ranked[0][0]<min(cut,ranked[1][0]) else "abstain"
            data={"choices":{name:decision(roles) for name,roles in {
                "identical":("copy","foil1"),"related":("relative","foil1"),
                "broken":("broken","foil1"),"absent":("foil2","foil1")}.items()},
                "losses":{role:vals[r[role]]["loss"] for role in r if role!="query"}}
            for role,field in (("copy",0),("relative",1)):
                choices=vals[r[role]]["choices"]
                # All candidate handles in this partition, including ones hidden by a tied assignment,
                # recovered from the custodian's independently constructed handle commitments.
                from seabor_calibration import digest
                concepts={key["words"][h][0] for h in choices}
                target={key["words"][digest("opaque-word",r[role],c)[:24]][field] for c in concepts}
                counts=Counter(total=len(choices),correct=0,wrong=0,abstain=0,available=0)
                for h,w in choices.items():
                    truth=key["words"][h][field]
                    counts["available"]+=truth in target
                    counts["abstain" if w is None else "correct" if truth==key["words"][w][field] else "wrong"]+=1
                data[role]=dict(counts)
            panels[key["query_name"]]=data
        answer[method]={"strict_loss_cutoff":cut,"panels":panels}
    return answer


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("stage",choices=["predict","grade"])
    ap.add_argument("input",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument("--key",type=Path)
    args=ap.parse_args()
    data=json.loads(args.input.read_bytes())
    if args.stage=="predict":
        assert args.key is None
        output=predict(data)
    else:
        output=grade(data,json.loads(args.key.read_bytes()))
    write_once(args.output,output)
