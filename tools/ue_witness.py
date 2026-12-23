"""Check E2428 archived donor choices against rolewise bounds on recorded slots."""
import json,sys
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'reports/unspaced_end'
def verify(R,z):
    X=z['observed'];n=Counter(R[int(i)]['h'] for i in X)
    a=z['coherent']
    L=F();U=F()
    for i,V in X.items():
        w=F(1,len(n)*n[R[int(i)]['h']])
        for j,v in enumerate(V):
            d,p,_,_=v['hits']
            t=w if j==0 else -w/(len(V)-1)
            L+=min(t*(d==0),t*(p==0));U+=max(t*(d==0),t*(p==0))
    # Relax all word dependencies. Here even the relaxation is attained.
    for witness,bound,opt in zip(a['attained'],a['bounds'],(L,U),strict=True):
        assert F(witness[0])==F(bound)==opt
        choices={(i,k):v for i,k,v in witness[1]}
        assert len(choices)==len(witness[1])
        sheets=defaultdict(set)
        for i,r in enumerate(R):
            k=0
            while k<len(r['a']):
                m=k+1
                while m<len(r['a']) and not r['d'][m-1]:m+=1
                bits=choices.pop((i,k),0)
                assert 0<=bits<1<<(m-k-1)
                bag=[r['a'][k]]
                for word in r['a'][k+1:m]:
                    if bits%2:bag.append(word)
                    else:bag[-1]+=word
                    bits//=2
                for t in bag:sheets[t].add(r['h'])
                k=m
        assert not choices
        value=F()
        for i in X:
            r=R[int(i)]
            A=[int(sheets[r['a'][k]]=={r['h']}) for k in [-1,*r['ids']]]
            assert all(r['h'] in sheets[r['a'][k]] for k in [-1,*r['ids']])
            value+=(A[0]-F(sum(A[1:]),len(A)-1))/(len(n)*n[r['h']])
        assert value==opt
    return [str(L),str(U)]
if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.dont_write_bytecode):raise RuntimeError
    rows=json.loads((D/'rows.json').read_bytes())
    score=json.loads((D/'score.json').read_bytes())
    for w in ('IT','ZL'):print(w,verify(rows[w],score[w]))
