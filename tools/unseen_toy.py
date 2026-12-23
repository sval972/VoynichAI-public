"""20 independent known-answer corpora per mechanism."""
import random,sys,statistics,math
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unseen_walk as u,unseen_frame as f
def stock(a):
    return [a+chr(98+i//8)*3+chr(110+i%8)*3+a for i in range(48)]
def run(condition,rep):
    rng=random.Random(f'diagnostic/{condition}/{rep}')
    names=stock('a')
    clues=[('R',s) for s in stock('z')]
    assert not any(f.near(x,y) for i,x in enumerate(names) for y in names[i+1:]+stock('z'))
    plant=condition=='plant'
    C={w:Counter(rng.sample(clues[(i//24)*24:(i//24+1)*24] if plant else clues,4)) for i,w in enumerate(names)}
    choices=[c for c in clues if any(c in y for y in C.values())]
    queries=[]
    labels=[]
    for i in range(200):
        a,b=rng.choice(names[:24]),rng.choice(names[24:])
        gaps=tuple((rng.choice([c for c in sorted(pool) if not C[a][c]+C[b][c]]),)
                   for pool in [set(choices)&set(clues[:24]),set(choices)&set(clues[24:])])
        correct=True if plant else bool(rng.randrange(2))
        if rng.randrange(2):gaps=gaps[::-1];correct=not correct
        queries.append(((a,b),gaps));labels.append(correct)
    res,mov=u.predict(C,queries,f'toy/{condition}/{rep}')
    score=Counter()
    mean=statistics.mean
    bits=[]
    for r,label in zip(res,labels):
        d=r['log_odds'][0]
        assert abs(r['log_odds'][1])<1e-12
        assert u.accuracy(d)+u.accuracy(-d)==1
        x=d if label else -d
        a=u.accuracy(x)
        assert not plant or (a==1 if r['zero']<4 else a==.5)
        score['tie' if a==.5 else 'win' if a else 'loss']+=1
        score['no_path']+=int(r['zero']==4)
        score['one_path_cell']+=int(r['zero']==3)
        bits.append([1+u.logp(v if label else -v) for v in r['log_odds']])
    gains=list(map(mean,zip(*bits)))
    acc=(score['win']+score['tie']*.5)/200
    return dict(counts=score,accuracy=acc,bits=gains[0],beats=sum(gains[0]>g for g in gains[2:]),
                partial=acc>=.55 and min(gains[0],gains[0]-gains[1])>=.01)
if __name__=='__main__':
    assert __debug__
    result={}
    for case in ('plant','rival'):
        ds=[run(case,i) for i in range(20)]
        result[case]=ds
        print(case,sum((d['counts'] for d in ds),Counter()),sum(d['partial'] for d in ds))
        for k in ('accuracy','bits','beats'):
            vals=[t[k] for t in ds]
            print(k,statistics.mean(vals),statistics.stdev(vals),min(vals),max(vals))
    f.save('toy.json',result)
