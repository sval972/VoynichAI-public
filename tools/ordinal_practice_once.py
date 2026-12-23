"""Isolated exposed historical practice. No real target, no learner I/O."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from time import process_time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from ordinal_consensus import budget,predict,singleton
from free_hull_invented import collision
from free_hull_verify import uniquely_decodable

def pinned(p,h):
    raw=p.read_bytes()
    if sha256(raw).hexdigest()!=h:raise ValueError
    return raw


def source():
    base=ROOT/'literature/raw/MARGIN_COLUMN'
    pinned(base/'osta_license.md','b1dc6cfbfc8a8fa18c77c66943087fa4cc007fae1b184c228fee81144c4b7257')
    text=pinned(base/'osta_lap.txt','dbb273f451f89a811ae2a09cf08d8bea4bace7ee3a5399b2901342660feae0d5').decode()
    starts=list(re.finditer(r'\{RUB\.',text))
    out=[]
    discrepancies=[]
    for g,(start,count) in enumerate(zip((91,123,154,185,216),(14,26,28,26,24),strict=True)):
        batch=[]
        for j in range(30):
            i=start+j
            lead=text[starts[i].end():starts[i+1].start()].split('{IN',1)[1]
            s=' '.join(re.sub(r'-\s*\n\s*','',lead).split())
            field=re.search(r'(?i)\bde(?:l|\[l\])(?:os)?\.?\s+(.{1,25}?)\s+grados?\b',s[:90])[1]
            core=field.replace('<<o>>','')
            if not re.fullmatch('[.xvij]+',core):continue
            t=core.replace('.','').replace('j','i')
            assert t
            digits=[dict(i=1,v=5,x=10)[c] for c in t]+[0]
            value=sum(a if a>=b else -a for a,b in zip(digits,digits[1:]))
            if value!=j+1:discrepancies.append((g,j+1,value))
            batch.append((t,value,j+1))
        assert len(batch)==count
        out.append(batch)
    assert discrepancies==[(0,29,19),(1,25,15)]
    return out


def plant(g,arm,seq):
    # Distinct opaque alphabets and local role assignments. Reading receives only the set.
    seed=f'ordinal-illustration-1/{g}/{arm}/'
    idx=sorted(range(3),key=lambda i:sha256((seed+str(i)).encode()).digest())
    a,b,c=[chr(0x1000+6*g+3*arm+i) for i in idx]
    pieces=(a,b,c) if arm==0 else (a,a+b,a+c)
    pieces=pieces[g%3:]+pieces[:g%3]
    assert collision(set(pieces)) is None and uniquely_decodable(pieces)
    assert any(x.startswith(y) for x in pieces for y in pieces if x!=y)==bool(arm)
    sign=-1 if (g+arm)%2 else 1
    table=dict(zip('ivx',pieces))
    X=[''.join(table[c] for c in w)[::sign] for w in seq]
    assert len(set(X))==len(set(seq))
    return X


def forecasts(x,guard):
    S=frozenset(x)
    exact,one,support=predict(S,guard)
    return {name:{w:answers[w] for w in S} for name,answers in
            [('isolated',{w:singleton(w) for w in S}),('all',exact),('allow_one',one)]},support


def aggregate(x,calls,batch):
    votes=[calls[w] for w in x]
    def count(i):
        good=sum(v==row[i] for v,row in zip(votes,batch,strict=True))
        wrong=sum(v is not None and v!=row[i] for v,row in zip(votes,batch,strict=True))
        silent=votes.count(None)
        assert good+wrong+silent==len(x)
        return [good,wrong,silent]
    return dict(n=len(x),calls=len(x)-votes.count(None),transmitted=count(1),rubric=count(2),
                faithful_mismatch=sum(v==t!=r for v,(_,t,r) in zip(votes,batch,strict=True)))


def run(groups):
    guard=budget(30,12000000)
    pending=[]
    for g,group in enumerate(groups):
        for a in (0,1):
            guard()
            x=plant(g,a,[t for t,_,_ in group])
            forecasts_here,support=forecasts(x,guard)
            pending.append((g,a,x,forecasts_here,support))
    # Only after both independent searches on every pure set.
    summary=[]
    for g,a,x,f,h in pending:
        metrics={k:aggregate(x,m,groups[g]) for k,m in f.items()}
        summary.append(dict(section=g+1,arm=a,types=len(set(x)),counts=metrics,
                            support=h))
    assert all(sum(z['counts']['all']['n'] for z in summary if z['arm']==a)==sum(map(len,groups)) for a in (0,1))
    def passrow(z):
        y=z['counts']['allow_one']
        return y['calls']*2>=y['n'] and y['transmitted'][1]==0 and y['calls']>z['counts']['isolated']['calls']
    return dict(rows=summary,lead=all(map(passrow,summary)),steps=guard())


def invented():
    # Simulate repetition and intentionally incorrect rubric numbers, all variants present.
    from ordinal_consensus import vocabulary
    rows=[(''.join('ivx'[i] for i in p),n,n) for p,n in vocabulary().items()]
    rows+= [('iv',4,5)]
    result=run([rows])
    assert result['lead']
    for z in result['rows']:
        assert z['types']==36
        assert z['counts']['allow_one']['faithful_mismatch']==1
        assert z['counts']['all']['transmitted']==[37,0,0]
    print('practice fixture passed')


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    if sys.argv[1:]==['invented']:invented()
    elif sys.argv[1:]==['practice']:
        result=ROOT/'reports/ORDINAL_PRACTICE_COUNTS.json'
        with result.open('x',encoding='ascii',newline='\n') as f:
            start=process_time()
            try:
                for name,h in (
                    ('free_hull_invented','38978246d12c033ea1c57ec62aad91566ca47e74c54a13ec27bc98ba3cc45a65'),
                    ('free_hull_verify','303da347cdc021a07f0527a383a526bf4c9f2f518c17504dc2b7810cf0bd9278'),
                    ('ordinal_consensus','96d79f747b42eb2a3124e054dc8b879f7c105f8d4efbf950d49690de95b36dc0')):
                    pinned(HERE/(name+'.py'),h)
                answer=run(source())
                assert process_time()-start<30 and len(answer['rows'])==10
                answer['cpu_seconds']=round(process_time()-start,4)
            except BaseException:
                f.write('{"incomplete":true}\n')
                sys.exit(1)
            f.write(json.dumps(answer,indent=1,sort_keys=True)+'\n')
        print('completed')
    else:sys.exit(2)
