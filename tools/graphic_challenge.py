"""Independent audit of artificial event-level link scores, with a one-use held challenge."""
from itertools import combinations,product
from pathlib import Path
from fractions import Fraction as F
import sys,os,hashlib,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import graphic_make as make
import graphic_pairing as loc
D=Path(__file__).resolve().parents[1]/'reports/graphic_site'

def score(key,pred):
    allpairs,ends=key
    visible={(z,i,j) for z,i,j in allpairs if None not in (i,j)}
    lt={(z,i) for z,i,j in visible}
    rt={(z,j) for z,i,j in visible}
    pl={(z,i) for z,i,j in pred}
    pr={(z,j) for z,i,j in pred}
    assert len(pl)==len(pr)==len(pred)
    pool=set(ends)
    assert len(pool)==len(ends)
    negative=pool-{(z,i,'L') for z,i in lt}-{(z,j,'R') for z,j in rt}
    used={(z,i,'L') for z,i in pl}|{(z,j,'R') for z,j in pr}
    return dict(all=len(allpairs),visible=len(visible),hit=len(visible&pred),
        wrong=len(pred-visible),miss=len(visible-pred),lost=len(allpairs)-len(visible),
        unsupported=sum((z,i) not in lt or (z,j) not in rt for z,i,j in pred),
        novel=len(used-pool),negative=len(negative),false_end=len(negative&used),abstain=len(pool-used))

def verify(hidden,pred):
    truth,anchors=hidden
    # Signed incidence dictionaries, derived from the opposite direction.
    goal={}
    possible=0
    for z,i,j in truth:
        if i is not None and j is not None:
            assert (z,i,'L') in anchors and (z,j,'R') in anchors
            goal[z,i,'L']=j
            goal[z,j,'R']=i
            possible+=1
    assert len(goal)==2*possible
    offered={}
    wrong=hit=no=0
    for z,i,j in pred:
        offered[z,i,'L']=j
        offered[z,j,'R']=i
        if goal.get((z,j,'R'))==i:hit+=1
        else:wrong+=1
        no+=((z,i,'L') not in goal or (z,j,'R') not in goal)
    missing=sum((z,i,t) in goal and offered.get((z,i,t))!=goal[z,i,t] for z,i,t in anchors)
    assert missing%2==0
    return dict(all=len(truth),visible=possible,hit=hit,wrong=wrong,miss=missing//2,
        lost=sum(i is None or j is None for z,i,j in truth),unsupported=no,
        novel=sum(e not in anchors for e in offered),negative=sum(e not in goal for e in anchors),
        false_end=sum(e not in goal and e in offered for e in anchors),
        abstain=sum(e not in offered for e in anchors))

def invariant(obs,out):
    seg,boxes=obs
    # reflect x and reverse all input ordering, scale and translate.
    for u in (1,-1):
        def box(z):
            a,b,c,d=z
            return (13+3*u*(a if u>0 else c),3*b-7,13+3*u*(c if u>0 else a),3*d-7)
        def reflect(v):
            x,y,X,Y,r=v
            if u<0:x,X,y,Y=X,x,Y,y
            return 13+3*u*x,3*y-7,13+3*u*X,3*Y-7,3*r
        f=loc.infer(tuple(map(reflect,seg[::-1])),tuple(map(box,boxes[::-1])))
        n=len(seg)-1
        for p,q in zip(out,f):
            assert {(box(z),n-i,n-j) if u>0 else (box(z),n-j,n-i) for z,i,j in p}==q

def brute(L,R,c):
    scores={}
    for k in range(min(len(L),len(R))+1):
        for x in combinations(L,k):
            for y in combinations(R,k):
                p=tuple(zip(x,y))
                if all(c[e]>0 for e in p):scores[p]=sum(c[e] for e in p)
    z=max(scores.values())
    return z,set.intersection(*(set(p) for p,v in scores.items() if v==z))

def test():
    checks=0
    for n,m in product(range(4),repeat=2):
        L=list(range(n))
        R=list(range(m))
        for scores in product((0,1,2),repeat=n*m):
            c=dict(zip(product(L,R),scores))
            assert brute(L,R,c)==loc.globalmatch(L,R,c)
            checks+=1
    # height errors bounded by 1 on both sides, separation 5 > 4.
    z=(0,-10,5,30)
    for err in product(range(-1,2),repeat=6):
        h=[5*i+err[i] for i in range(3)]+[5*i+err[i+3] for i in range(3)]
        seg=[(-10,y,0,y,1) for y in h[:3]]+[(5,y,15,y,1) for y in h[3:]]
        assert loc.infer(seg,[z])==[{(z,i,i+3) for i in range(3)}]*2
    for name in make.REGIMES:
        obs,key=make.invent('fixture',0,name)
        out=loc.infer(*obs)
        invariant(obs,out)
        for p in out:assert score(key,p)==verify(key,p)
        key[0].clear()
        key[1].reverse()
        assert loc.infer(*obs)==out
        seg,boxes=obs
        perm=list(range(len(seg)))[1::2]+list(range(len(seg)))[::2]
        for p,q in zip(out,loc.infer([seg[j] for j in perm],boxes)):
            assert {(z,perm[i],perm[j]) for z,i,j in q}==p
    twins=((-3,2,0,2,3),(-4,2,0,2,3),(5,1,8,1,3),(5,3,8,3,3))
    assert loc.infer(twins,[z])==[set(),set()]
    for a,b in ((2,3),(3,2)):
        key=([(z,0,a),(z,1,b)],[(z,i,'L' if i<2 else 'R') for i in range(4)])
        assert score(key,{(z,0,2),(z,1,3)})['hit']==(2 if a==2 else 0)
    print('small score matrices',checks,'drift cases',3**6)

def cases():
    for n in range(40):
        for name in make.REGIMES:
            obs,key=make.invent('held',n,name)
            out=loc.infer(*obs)
            invariant(obs,out)
            for method,p in zip(('local','ordered'),out):
                z=score(key,p)
                assert z==verify(key,p)
                yield dict(book=n,regime=name,method=method,**z)

def encode(v):return (json.dumps(v,sort_keys=True)+'\n').encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def bind():
    return {p.name:digest(p.read_bytes()) for p in
        (Path(__file__).resolve(),Path(loc.__file__),Path(make.__file__),D/'MN.md')}

def main():
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    action,=sys.argv[1:]
    lock=D/'MN.json'
    flag=D/'O_attempt'
    data=D/'O.jsonl'
    receipt=D/'O_done.json'
    if action=='test':return test()
    if action=='lock':
        with lock.open('xb') as f:f.write(encode(bind()))
        return
    assert lock.read_bytes()==encode(bind())
    if action=='held':
        assert not any(os.path.lexists(v) for v in (flag,data,receipt))
        flag.touch(exist_ok=False)
        start=time.perf_counter()
        with data.open('xb') as f:
            for r in cases():
                f.write(encode(r))
                if r['regime']=='erased':f.flush()
        assert encode(bind())==lock.read_bytes()
        with receipt.open('xb') as f:
            f.write(encode(dict(seconds=time.perf_counter()-start,bytes=data.stat().st_size,
                sha256=digest(data.read_bytes()),binding=digest(lock.read_bytes()))))
    else:assert action=='audit'
    b=data.read_bytes()
    z=json.loads(receipt.read_bytes())
    assert z['binding']==digest(lock.read_bytes()) and z['sha256']==digest(b) and z['bytes']==len(b)
    rows=[json.loads(v) for v in b.splitlines()]
    assert len(rows)==560 and {(t['book'],t['regime'],t['method']) for t in rows}==set(product(
        range(40),make.REGIMES,['local','ordered']))
    print(z)
    for name,method in product(make.REGIMES,['local','ordered']):
        group=[r for r in rows if (r['regime'],r['method'])==(name,method)]
        for t in group:
            assert t['all']==t['hit']+t['miss']+t['lost'] and t['unsupported']<=t['wrong']
            assert t['abstain']+2*(t['hit']+t['wrong'])==2*t['visible']+t['negative']+t['novel']
        print(name,method,*[sum(t[k] for t in group) for k in ('all','visible','hit','wrong','miss',
              'lost','unsupported','novel','negative','false_end','abstain')])
if __name__=='__main__':main()
