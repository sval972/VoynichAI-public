"""Custodian generates blinded historical links, seals all predictions, then grades."""
from collections import Counter,defaultdict
from itertools import permutations
from hashlib import sha256
from pathlib import Path
import random,json
from tools.alberti_held_pairs import sample
from tools.indicator_state_layout import OUT
from tools.margin_disk_feasibility import latin
from tools.anonymous_disk_reader import predict,test_small

def encoded(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()

def freeze(path,value):
    data=encoded(value)
    if path.exists():assert path.read_bytes()==data
    else:
        with path.open("xb") as f:f.write(data)
    return sha256(data).hexdigest()

def run():
    test_small()
    books={b:latin(b) for b in ("GEN","EXO","LEV")}
    old=json.loads((OUT/"held_pairs.json").read_bytes())
    preds={};truth={}
    for row in old["results"]:
        book,case=row["book"],row["case"]
        rng=random.Random("anonymous-link/1/"+str(case)+book)
        def code():return f"{rng.getrandbits(96):024x}"
        states=[code() for _ in range(8)];groups=[code() for _ in range(20)];symbols=[code() for _ in range(24)]
        fit=set(sample(books["GEN"],case));held=Counter(sample(books[book],case))
        shifts=random.Random(237700+case).sample(range(24),8)
        switched={}
        for s in range(8):
            categories=defaultdict(list)
            for p in range(20):categories[((s,p) in fit,(s,p) in held)].append(p)
            for subset in categories.values():
                for p,new in zip(subset,rng.sample(subset,len(subset)),strict=True):switched[s,p]=new
        for mode in ("true","altered","misaligned"):
            group=lambda s,p:groups[switched[s,p] if mode=="misaligned" else p]
            inputs={s:{} for s in states}
            for s,p in fit:inputs[states[s]][group(s,p)]=symbols[(p+shifts[s])%24]
            offers=[]; key={}
            t,a,b=row["swap"]
            for (s,p),n in held.items():
                if (s,p) in fit:continue
                serial=code(); offers.append((serial,states[s],group(s,p)))
                altered=p in (a,b) and s==t
                x=({a:b,b:a}[p] if altered and mode=="altered" else p)
                key[serial]=dict(y=symbols[(x+shifts[s])%24],occurrences=n,exercised=altered)
            rng.shuffle(offers)
            id_=f"{book}-{case:02d}-{mode}"
            preds[id_]=predict(inputs,set(symbols),offers)
            # Replacing every opaque alphabet by a disjoint coding preserves each answer.
            rename=lambda s:"R"+s[::-1]
            alt_inputs={rename(s):{rename(g):rename(c) for g,c in m.items()} for s,m in inputs.items()}
            check=predict(alt_inputs,set(map(rename,symbols)),[(h,rename(s),rename(g)) for h,s,g in offers])
            for h,pred in preds[id_].items():
                for k in ("disk","free"):assert sorted(map(rename,pred[k]))==check[h][k]
            truth[id_]=key
    path=OUT/"anonymous_predictions.json.gz"
    import gzip
    payload=gzip.compress(encoded(preds),mtime=0)
    if path.exists():assert path.read_bytes()==payload
    else:
        with path.open("xb") as f:f.write(payload)
    del preds
    saved=json.loads(gzip.decompress(path.read_bytes()))
    results={}
    for id_,keys in truth.items():
        stats=Counter()
        for h,row in keys.items():
            pred=saved[id_][h];d=pred["disk"];free=pred["free"]
            assert free
            stats["total"]+=1;stats["no_peer"]+=not pred["peer"];stats["exercised"]+=row["exercised"]
            stats["independent_forced"]+=len(free)==1
            if len(d)==0:status="abstain"
            elif len(d)>1:status="contradiction"
            else:status="correct" if d[0]==row["y"] else "wrong"
            stats[status]+=1;stats[status+"_occurrences"]+=row["occurrences"]
            if len(d)==1 and len(free)>1:stats["beyond_independent_"+status]+=1
            if row["exercised"]:stats["exercised_"+status]+=1
        results[id_]=stats
    freeze(OUT/"anonymous_link_results.json",dict(prediction_sha256=sha256(payload).hexdigest(),results=results))
    for b in ("EXO","LEV"):
        for mode in ("true","altered","misaligned"):
            rows=[r for k,r in results.items() if k.startswith(b) and k.endswith(mode)]
            tot=sum(rows,Counter());print(b,mode,dict(tot),"passages with wrongs/conflicts",sum(bool(r["wrong"]+r["contradiction"]) for r in rows),"with forecasts",sum(bool(r["wrong"]+r["correct"]) for r in rows))
if __name__=="__main__":run()
