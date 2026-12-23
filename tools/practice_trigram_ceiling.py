"""Guaranteed upper bound on any substitution's single-profile suffix strength."""
from collections import Counter,defaultdict
from itertools import permutations,product
from pathlib import Path
from random import Random
from src.statistics.expansion_endpoint_codes import assignment
from tools import phase1_lock_calibration as c
from tools.monitored_study_pass import run


def assign(rows):
    if not rows:return 0
    if len(rows)==1:return max(next(iter(rows.values())).values())
    shift=1-min(min(v.values()) for v in rows.values())
    positive={a:{x:w+shift for x,w in v.items()} for a,v in rows.items()}
    key,_=assignment(positive)
    assert len(key)==len(rows) and len(set(key.values()))==len(key)
    return sum(rows[a][x] for a,x in key.items())


def integer_score(tape,key,logs):
    x=[key[z] for z in tape]
    return sum(int(logs[a,b,d]) for a,b,d in zip(x,x[1:],x[2:]))


def ceiling(tape,logs):
    by_middle=defaultdict(lambda:defaultdict(Counter))
    for a,b,d in zip(tape,tape[1:],tape[2:]):by_middle[b][a][d]+=1
    k=len(logs)
    letters=range(k)
    possible={(x,y):sorted((int(logs[x,y,z]) for z in letters if z not in (x,y)),reverse=True)
              for x in letters for y in letters}
    middle={}
    for b,predecessors in by_middle.items():
        middle[b]={}
        for y in letters:
            prev={};fixed=0
            for a,counts in predecessors.items():
                multiplicities=sorted((n for z,n in counts.items() if z not in (a,b)),reverse=True)
                options={}
                for x in ([y] if a==b else [u for u in letters if u!=y]):
                    value=counts[a]*int(logs[x,y,x])
                    if a!=b:value+=counts[b]*int(logs[x,y,y])
                    value+=sum(n*w for n,w in zip(multiplicities,possible[x,y]))
                    options[x]=value
                if a==b:fixed=options[y]
                else:prev[a]=options
            middle[b][y]=fixed+assign(prev)
    return assign(middle)


def fixtures():
    rng=Random(3805);cases=0
    for k in (2,3,4,5):
        logs=c.np.asarray([rng.randrange(-10000,0) for _ in range(k**3)]).reshape(k,k,k)
        seqs=product(range(2),repeat=6) if k==2 else ([rng.randrange(k) for _ in range(10)] for i in range(35))
        for s in seqs:
            true=max(integer_score(s,key,logs) for key in permutations(range(k)))
            assert ceiling(s,logs)>=true
            cases+=1
        s=[0]*12
        assert ceiling(s,logs)==max(10*int(logs[i,i,i]) for i in range(k))
    return cases


def main():
    cases=fixtures()
    refs=c.load(c.BOX/"reference.json");models={l:c.model(ts) for l,ts in refs.items()}
    locks=c.load(c.BOX/"locks.json");first=c.load(c.BOX/"first.json")
    rows=[]
    for author,right in (("Guizot","F"),("Sallust","L")):
        for i in range(4):
            h=c.key(["query",author,i,"full"])[:24];original=first[h]
            assert len(original)==144
            shuffled=list(original)
            Random(c.key(["all-key-ceiling/practice/v1",author,i])).shuffle(shuffled)
            assert Counter(original)==Counter(shuffled)
            for order,tape in (("original",original),("shuffled",shuffled)):
                for lang,(_,logs,floor) in models.items():
                    threshold=round(floor*142*1000000)
                    assert threshold/142/1000000==floor
                    upper=ceiling(tape,logs)
                    scores=[]
                    for key,*_ in locks[h]["options"][lang]:
                        assert sorted(key)==list(range(26))
                        scores.append(integer_score(tape,key,logs))
                    assert max(scores)<=upper
                    status="excluded" if upper<threshold else "witness" if max(scores)>=threshold else "inconclusive"
                    rows.append(dict(author=author,trial=i,order=order,profile=lang,right=lang==right,
                                     triples=142,upper=upper,floor=threshold,locked_scores=scores,status=status))
    return dict(exhaustive_tests=cases,rows=rows)


if __name__=="__main__":
    folder=Path("results/preparation/phase1/trigram_ceiling");folder.mkdir(parents=True,exist_ok=True)
    run(folder,"practice",main,cpu_cap=180,memory_cap=512*1024**2)
