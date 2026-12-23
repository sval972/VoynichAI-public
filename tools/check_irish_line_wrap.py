"""Independent surface reconstruction, longest fitting prefix and tiny controls."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations,product,permutations
from math import comb,isclose,fsum
from pathlib import Path
from unicodedata import normalize,category
from hashlib import sha256
import re,sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_line_wrap as w


def prefix(L,k,cap):
    start=0
    first=True
    while start<len(L):
        if len(L[start])>cap:
            yield 'overlong',[L[start]]
            start+=1
            first=True
            continue
        room=k if first else cap
        end=start
        while end<len(L) and len(' '.join(L[start:end+1]))<=room:
            end+=1
        if end==start:
            yield 'skip',[]
        else:
            kind='forced' if end==len(L) else 'interrupted' if len(L[end])>cap else 'wrapped'
            yield kind,L[start:end]
        first=False
        start=end


def alt(v,stock):
    if len(v)<3:
        return None
    z=[stock.get(x,1.) for x in v[1:] if len(x)==len(v[-1])]
    if len(z)<2:
        return None
    values=[x-fsum(z[:i]+z[i+1:])/(len(z)-1) for i,x in enumerate(z)]
    assert abs(fsum(values))<1e-10
    return z[-1],fsum(z[:-1])/(len(z)-1),len(z)-1,len(set(z))>1,fsum(q*q for q in values)/len(z)


def equal(a,b):
    assert (a is None)==(b is None)
    if a is not None:
        assert len(a)==len(b) and all(isclose(x,y,abs_tol=1e-12,rel_tol=1e-12) for x,y in zip(a,b))


def independent(raw):
    bypool={'N':[],'A':[]}
    for block in raw.decode().strip().split('\n\n'):
        sid,txt,*lines=block.splitlines()
        i=int(sid.split()[-1])
        v=bypool['N' if i<2925 else 'A']
        surface=txt[9:]
        pos=0
        end=None
        for j,row in enumerate(lines,1):
            cols=row.split('\t')
            word=surface[pos:pos+len(cols[1])]
            assert word==cols[1] and j==int(cols[0])
            normalized=normalize('NFC',word.lower())
            ok=all(category(c)[0]=='L' for c in normalized) and bool(re.fullmatch(
                r'(?:_|SpaceAfter=No|NamedEntity=[^|]+)(?:\|(?:SpaceAfter=No|NamedEntity=[^|]+))*',cols[9]))
            if ok:
                if end is None or pos!=end+1:
                    v.append((i,j,[]))
                v[-1][-1].append(normalized)
                end=pos+len(word)
            else:
                end=None
            pos+=len(word)
            if surface[pos:pos+1]==' ':
                pos+=1
        assert pos==len(surface)
    return bypool


def verify(r):
    obj=json.loads((w.OUT/(r+'.json')).read_bytes())
    raw=w.m.TRAIN.read_bytes()
    assert sha256(raw).hexdigest()==w.m.DIGEST
    banks=independent(raw)
    source,counts=w.parse(raw)
    assert banks==source and obj['counts']==counts
    for p,bank in banks.items():
        c=obj['counts'][p]
        assert len(bank)==c['runs'] and sum(len(L) for i,j,L in bank)==c['ordinary']
        assert c['ordinary']-c['runs']==c['edges']
    freq=Counter(x for i,j,L in banks['N' if r=='A' else 'A'] for x in L)
    n=freq.total()
    total=comb(n,3000)
    expected={k:comb(n-k,3000)/total for k in set(freq.values())}
    lookup={x:expected[f] for x,f in freq.items()}
    stock=w.inventory(source['N' if r=='A' else 'A'])
    assert len(lookup)==obj['types']
    for x,p in lookup.items():
        assert isclose(p,stock[x],rel_tol=1e-12,abs_tol=1e-14)
    for k,offset in enumerate(obj['offsets'],1):
        lines=Counter()
        events={'wrapped':[],'forced':[]}
        for sid,j,L in banks[r]:
            seq=list(prefix(L,k,48))
            if k==48:
                assert seq==list(w.pack(L))
            for kind,v in seq:
                lines[kind]+=1
                if kind not in events or (k!=48 and kind=='forced'):
                    continue
                vals=alt(v,lookup)
                if k==48:
                    equal(vals,w.measure(v,stock))
                if vals:
                    events[kind].append((sid,j,vals))
        assert offset['skips']==lines['skip'] and offset['scored']==len(events['wrapped'])
        assert isclose(offset['sum_gap'],fsum(t[0]-t[1] for _,_,t in events['wrapped']),abs_tol=1e-9)
        if k==48:
            for name,rows in events.items():
                z=obj['stats'][name]
                assert z['scored']==len(rows) and z['lines']==lines[name]
                assert z['unequal']==sum(q[3] for i,j,q in rows)
                assert z['candidates']==sum(q[2] for i,j,q in rows)
                assert z['sentences']==len({i for i,j,t in rows})
                assert z['runs']==len({(i,j) for i,j,t in rows})
                if rows:
                    equal([z['final'],z['body'],z['variance']],
                          [fsum(q[t] for i,j,q in rows)/len(rows)**(1+(t==4)) for t in [0,1,4]])
    assert len(obj['offsets'])==48
    print('checked run boundaries, combinations, both line populations, 48 offsets',r)


def inventions():
    for n in range(1,10):
        for k,f in product(range(n+1),repeat=2):
            p=Q(sum(all(i>=f for i in subset) for subset in combinations(range(n),k)),comb(n,k))
            assert p==Q(comb(n-f,k),comb(n,k)) and isclose(float(p),w.absence(n,f,k))
    for cap in range(1,6):
        for v in product(['a','bb','ccc','dddddd'],repeat=5):
            for k in range(1,cap+1):
                assert list(prefix(list(v),k,cap))==list(w.pack(v,k,cap=cap))
    for v in product([0.,.25,1.],repeat=4):
        deltas=[p[-1]-sum(p[:-1])/3 for p in permutations(v)]
        assert abs(fsum(deltas))<1e-12
        assert isclose(fsum(x*x for x in deltas)/24,w.variance(v),abs_tol=1e-14)
    # Perfectly shared parity of two identical two-slot shuffles vs independent.
    assert sum(((x+y)/2)**2 for x,y in product([-1,1],repeat=2))/4==.5
    assert sum(((x+x)/2)**2 for x in (-1,1))/2==1
    L='k'*40
    stock={'a':0.,L:0.}
    for phase in range(3):
        words=([L,'a','b']*13)[phase:phase+36]
        results=[]
        for k in range(1,49):
            agg=w.evaluate([(0,0,words)],stock,k,True)['wrapped']
            expected=[alt(v,stock) for kind,v in prefix(words,k,48) if kind=='wrapped']
            ok=[u for u in expected if u]
            equal([agg['scored'],agg['sum_gap']],[len(ok),fsum(x-y for x,y,*_ in ok)])
            results.append((agg['scored'],agg['gap']))
        assert min(v for _,v in results)>.2732
        print('phase',phase,'full',results[-1],'range',min(results),max(results),
              min(v for _,v in results),max(v for _,v in results))
    # Two exchangeable words on a real overflow vs a forced stop.
    assert sum(w.evaluate([(0,0,[L,x,y,L])],stock,48,True)['wrapped']['gap']
               for x,y in permutations('ab'))==0
    z=w.evaluate([(0,0,[L,'a','b'])],stock,48,True)
    assert z['wrapped']['scored']==0 and z['forced']['gap']==1
    # True additive widths differ inside a typed width class.
    v=['zz','a','b','b','next']
    width={'zz':2,'a':1,'b':2,'next':4}
    k,line=next(w.pack(v,10,width.get,10))
    assert k=='wrapped' and line==v[:4]
    assert w.measure(line,stock)[:2]==(1.,.5)
    true=[x for x in line[1:-1] if width[x]==width[line[-1]]]
    assert true==['b']
    assert sum(w.measure(['zz',*order],stock)[0]-w.measure(['zz',*order],stock)[1]
               for order in permutations(line[1:]))==0
    # Nonadditive spacing: one extra unit between p and b.
    # A,B independently ordered with equal probability. Only one order keeps three.
    scored=[]
    for x,y in permutations('ab'):
        if len(' '.join(['p',x,y]))+int(x=='b')<=5:
            scored.append(w.measure(['p',x,y],stock))
    assert len(scored)==1 and scored[0][:2]==(1.,0.)
    print('tiny budgets, offsets, exchange, stops, hidden width and dependence passed')


if __name__=='__main__':
    assert __debug__
    if sys.argv[1:]==['invented']:
        inventions()
    else:
        assert sys.argv[1] in ('A','N')
        verify(sys.argv[1])
