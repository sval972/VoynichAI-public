"""Independent replay via linear equations from repeated ciphertext values in the fit."""
import json,random
from collections import Counter,defaultdict
from tools.indicator_state_layout import OUT
from tools.margin_disk_feasibility import latin,OUTER,TAGS

def tokens(book,case):
    part=book[63*case:63*(case+1)]
    return [(s,OUTER.index(p)) for j,s in enumerate(TAGS) if s is not None for word in part[3*j:3*j+3] for p in word]

def replay():
    data=json.loads((OUT/"held_pairs.json").read_bytes())
    texts={b:latin(b) for b in ("GEN","EXO","LEV")}
    checks=0
    for row in data["results"]:
        case=row["case"];book=row["book"]
        generating=random.Random(237700+case).sample(range(24),8)
        pairs=tokens(texts["GEN"],case)
        observations={(s,p):(p+generating[s])%24 for s,p in pairs}
        by=defaultdict(list)
        for (s,p),c in observations.items():by[c].append((s,p))
        relative={0:0}
        while len(relative)<8:
            old=len(relative)
            for coincident in by.values():
                for s,p in coincident:
                    if s not in relative:continue
                    for t,q in coincident:
                        fixed=(relative[s]+p-q)%24
                        assert relative.setdefault(t,fixed)==fixed
            assert len(relative)>old
        wheel={}
        for (s,p),c in observations.items():assert wheel.setdefault((p+relative[s])%24,c)==c
        assert len(set(relative.values()))==8 and len(set(wheel.values()))==len(wheel)
        if len(wheel)==23:
            remaining=set(range(24))-set(wheel.values())
            wheel[(set(range(24))-set(wheel)).pop()]=remaining.pop()
        actual=tokens(texts[book],case)
        swap_s,a,b=row["swap"]
        assert (swap_s,a) in actual and (swap_s,a) not in observations and (swap_s,b) not in observations
        counts=defaultdict(Counter)
        for (s,p),freq in Counter(actual).items():
            label=wheel[(relative[s]+p)%24]
            assert label==(generating[s]+p)%24
            altered=(s==swap_s and p in (a,b))
            group="seen" if (s,p) in observations else "unseen"
            assert group=="seen" or len({c for (t,_),c in observations.items() if t==s})<=22
            for mode in ("disk","altered"):
                for model in ("disk","independent"):
                    call="undetermined" if model=="independent" and group=="unseen" else ("wrong" if altered and mode=="altered" else "correct")
                    counts["/".join((mode,model,group,"distinct"))][call]+=1
                    counts["/".join((mode,model,group,"occurrence"))][call]+=freq
        assert counts==row["grades"]
        checks+=1
    print(checks,"passage instances independently replayed")
if __name__=="__main__":replay()

