"""Separate cross-products, direct refits, tiny allocation and transfer checks."""
from collections import Counter,defaultdict
from itertools import combinations,product
from fractions import Fraction as F
from math import prod,lcm
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import irish_withholding as w
import check_irish_discovery as ref
m=w.m


def direct(train,drop,end):
    rows=[x for x in train if drop.isdisjoint(x[3:5])]
    totals=ref.parts(ref.matrix(rows))[1]
    return totals[end],not any(x[2][-1]==end for x in rows),not rows


def removed(a,b,k):
    return {'none':set(),'a':{a},'b':{b},'ab':{a,b}}[k]


def tiny(train,test):
    bank=w.Bank(train)
    for mode in w.BLOCKS:
        calls=[]
        for _,_,left,a,b,z in test:
            stop=removed(a,b,mode)
            score,absent,empty=direct(train,stop,left[-1])
            assert F(bank.value(left[-1],stop),bank.scale)==score
            assert bank.predict(left[-1],a,b,mode)==(score>0,absent,empty)
            calls.append(score>0)
        stats=w.arm(test,calls)
        def literal(exclude):
            total=F(1)
            for base in {x[4] for x in test}:
                v=[(x[-1],u) for x,u in zip(test,calls) if x[3]!=exclude and x[4]==base]
                mark=sum(i for i,y in v)
                law=[2**sum(v[k][1] for k in sl) for sl in combinations(range(len(v)),mark)]
                total*=F(len(law)*2**sum(i*y for i,y in v),sum(law))
            return total
        assert stats['exact']==m.digest(literal(None))
        assert stats['worst']==m.bit(min(literal(a) for a in {x[3] for x in test}))


def toys():
    # Panels consist of independent two-word sentences.
    def panel(roots,lexical):
        # The stored lexicon has a different pair of fixed whole words per object.
        words={r:{s:r if s.endswith('s') else 'x'+r for s in ('pa','ta','us','rs')} for r in roots}
        pairs=[(j,2,l,words[b][l] if lexical else ('x' if l=='pa' else '')+b)
               for j,(l,b) in enumerate(product(('pa','ta','us','rs') if lexical else ('pa','us','rs'),roots))]
        return ref.entries(pairs,'x')
    for lexical in [True,False]:
        a,b=panel(['ma','mi','mu','sa'],lexical),panel(['ma','mi','ke','da'],lexical)
        for train,test in [(a,b),(b,a)]:
            tiny(train,test)
            info=w.interventions(train,test,{'a'})
            assert info['none']['positive']==4
            assert info['none']['exact']==m.digest((F(24,13) if lexical else F(3,2))**4)
            assert info['ab']['worst_positive']==info['ab']['reduced_positive']==lexical
            assert info['ab']['exact']==m.digest((F(24,13) if lexical else F(1))**4)
    # Same aggregate LR as uniform with two distinguishable tilted laws.
    configs={'ma':(3,1,1,1),'mi':(2,1,1,0),'na':(4,1,4,1)}
    mixed=w.by_initial(configs)
    assert mixed['m']['exact']==m.digest(F(1)) and w.ident(mixed)=={'m'}
    for n in range(1,9):
        for m0,y in product(range(n+1),repeat=2):
            weights={2**sum(j<y for j in ix) for ix in combinations(range(n),m0)}
            assert (len(weights)>1)==(0<m0<n and 0<y<n)
    bank=[(0,i,a,a,b,int(i%3==0)) for i,(a,b) in enumerate(product(['a','b','c','d'],['a','i']))]
    for mask in product([False,True],repeat=len(bank)):
        tiny([x for x,ok in zip(bank,mask) if ok],bank)
    edges=[(0,j,a,b) for j,(a,b) in enumerate([('x','xx'),('a','b'),('xa','xb'),('b','xb'),('c','b')])]
    items=list(m.slots(edges,'x'))
    stripped=m.choose(items,'unique')
    assert len(stripped)==3 and stripped==ref.prune(ref.entries(edges,'x'),True)
    tiny(stripped,stripped)
    # Replacing any legal marked targets in a line cannot change the chosen vector.
    bank=w.Bank(stripped)
    views=set()
    for bits in product([False,True],repeat=6):
        line=['x']+['x'*u+s for u,s in zip(bits,['a','b','c','b','a','b'])]+['xx']
        rows=m.choose(list(m.slots([(0,j,l,r) for j,(l,r) in enumerate(zip(line,line[1:]))],'x')),'unique')
        views.add(tuple((j,a,b,bank.predict(l[-1],a,b,'ab')) for _,j,l,a,b,z in rows))
    assert len(views)==1
    print('two rival mechanisms, 256 donor panels, 64 overlap assignments, law equality passed')


def verify_values(train,test,stored):
    # A mixed cell's numerator is the sum of (mark_i-mark_j)(cue_i-cue_j)
    # over unordered pairs. Count lost pairs incident on each removed slot.
    cells=defaultdict(dict)
    indices=defaultdict(set)
    endings=Counter()
    for _,_,l,a,b,h in train:
        assert a not in cells[b]
        cells[b][a]=(l[-1],h)
        endings[l[-1]]+=1
    raw={}
    for b,v in cells.items():
        n=len(v)
        i=sum(z for e,z in v.values())
        if 0<i<n:
            for x in set(v)|{b}:
                indices[x].add(b)
            raw[b]=(n,i,Counter(v.values()))
    prod_bank=w.Bank(train)
    scale=prod_bank.scale
    baseline=ref.parts(ref.matrix(train))[1]
    checks=set(j*(len(test)-1)//12 for j in range(13))
    for mode in w.BLOCKS:
        bits=[]
        for j,(_,_,left,a,b,h) in enumerate(test):
            e=left[-1]
            stop=removed(a,b,mode)
            trace={}
            actual=prod_bank.value(e,stop,trace)
            total=baseline[e]*scale
            assert total.denominator==1
            score=total.numerator
            affected=set().union(*(indices[k] for k in stop))
            assert affected==trace.keys()
            for t in affected:
                n,i,g=raw[t]
                p,q=g[e,1],g[e,0]
                initial=p*(n-i)-q*i
                score-=initial*(scale//n)
                rem=0
                if t not in stop:
                    gone=[cells[t][x] for x in stop if x in cells[t]]
                    num=initial
                    for f,k in gone:
                        num-=((n-i-q) if f==e else -q) if k else (-(i-p) if f==e else p)
                    if len(gone)==2:
                        (f,k),(u,v)=gone
                        num+=(k-v)*((f==e)-(u==e))
                    if n>len(gone):
                        rem=num*(scale//(n-len(gone)))
                assert trace[t]==rem
                score+=rem
            assert score==actual
            if j in checks:
                truth,absent,empty=direct(train,stop,e)
                assert truth*scale==score
                assert prod_bank.predict(e,a,b,mode)==(truth>0,absent,empty)
                if 'a' in mode:
                    left=[v for v in train if stop.isdisjoint(v[3:5])]
                    assert not ref.parts(ref.matrix(left,True))[1][a]
            bits.append(score>0)
        score_check(test,bits,stored[mode])
        if mode=='none':
            original=bits
        assert stored[mode]['lost']==sum(x and not y for x,y in zip(original,bits))
        assert stored[mode]['gained']==sum(y and not x for x,y in zip(original,bits))


def score_check(rows,bits,summary):
    freq=defaultdict(Counter)
    for v,y in zip(rows,bits):
        freq[v[4]][y,v[-1]]+=1
    configs={k:ref.table(g,{True}) for k,g in freq.items()}
    total=ref.verify(summary,list(configs.values()))
    effects=defaultdict(lambda:F(1))
    for x,y in zip(rows,bits):
        base=x[4]
        n,i,k,t=configs[base]
        h=x[-1]
        effects[x[3]]*=ref.lr(n-1,i-h,k-y,t-h*y)/ref.lr(n,i,k,t)
    worst=total*min(effects.values())
    assert (m.bit(worst),worst>1)==(summary['worst'],summary['worst_positive'])


def verify():
    data,_=ref.parse(m.TRAIN.read_bytes())
    learned=w.read('classes')
    saved=w.read('surface')
    for d,r in ('NA','AN'):
        for c in 'hg':
            source=ref.entries(data[d],c)
            train=ref.prune(source,True)
            test=ref.prune(ref.entries(data[r],c),True)
            s=learned[d+c]
            bybase=ref.matrix(train)
            pieces,sums=ref.parts(bybase)
            cue=ref.select(sums)[0]
            held=defaultdict(list)
            for b,v in bybase.items():
                minus=pieces.get(b,{})
                held[b[0]].append(ref.table(v,{a for a in sums if sums[a]>minus.get(a,0)}))
            assert set(s['selected'])=={a for a,v in held.items() if ref.verify(s['classes'][a],v)>1}
            assert set(s['cue'])==cue
            obs=saved[d+c]
            verify_values(train,test,obs['blocks'])
            opening=obs['opening']
            known={x[4] for x in source}
            all_configs={k:ref.table(v,cue) for k,v in ref.matrix(test).items()}
            for a,z in opening['classes'].items():
                ref.verify(z,[v for k,v in all_configs.items() if k[0]==a])
            active={k[0] for k,(n,i,y,t) in all_configs.items() if i*(n-i)*y*(n-y)}
            assert set(opening['active'])==active
            for key in ('full','new'):
                configs={k:v for k,v in all_configs.items() if key=='full' or k not in known}
                for method,options in [('included',{True}),('excluded',{False}),('unrestricted',{True,False})]:
                    ref.verify(opening[key][method],[v for k,v in configs.items() if (k[0] in s['selected']) in options])
            print('independent withheld and opening checks',d+c,flush=True)


if __name__=='__main__':
    assert __debug__
    {'invented':toys,'verify':verify}[sys.argv[1]]()
