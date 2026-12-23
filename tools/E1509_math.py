"""Exact binary conditional word-order scores, invariant q/y/length pairing."""
from collections import defaultdict
from math import exp,fsum,log
from tools import E1505_math as previous


def flag(w):return int(w.startswith('q'))+2*int(w.endswith('y'))


def pairs(words):
    cells=defaultdict(list)
    for i in range(1,len(words)-1):cells[len(words[i]),flag(words[i])].append(i)
    return sorted((xs[j],xs[j+1]) for key,xs in sorted(cells.items()) for j in range(0,len(xs)-1,2))


def factor(a,b,F,index,law):
    x=F[index[a[-1]]][index[b[0]]]
    return x if law=='D' else .5*(x+F[index[b[-1]]][index[a[0]]])


def full(words,Fs,index,law):return [fsum(log(factor(a,b,F,index,law)) for a,b in zip(words,words[1:])) for F in Fs]


def score(words,i,j,Fs,W,index,audit,original=None):
    assert 0<i<j<len(words)-1 and len(words[i])==len(words[j]) and flag(words[i])==flag(words[j])
    if words[i]==words[j]:return dict(log_probabilities=[0.,0.,0.],contrasts=[0.,0.,0.],degenerate=True)
    alternative=list(words);alternative[i],alternative[j]=alternative[j],alternative[i]
    assert [flag(w) for w in alternative]==[flag(w) for w in words] and list(map(len,alternative))==list(map(len,words))
    logps=[]
    for law in ('D','R'):
        a=original[law] if original is not None else full(words,Fs,index,law)
        if audit:b=full(alternative,Fs,index,law)
        else:
            affected=sorted({k for k in (i-1,i,j-1,j) if 0<=k<len(words)-1})
            b=[value+fsum(log(factor(alternative[k],alternative[k+1],F,index,law))-log(factor(words[k],words[k+1],F,index,law)) for k in affected) for value,F in zip(a,Fs,strict=True)]
        actual=previous.logsum(w+x for w,x in zip(W,a,strict=True));other=previous.logsum(w+x for w,x in zip(W,b,strict=True));p=actual-previous.logsum([actual,other]);assert p<=1e-10
        logps.append(p)
    d,r=logps;c=-log(2)
    return dict(log_probabilities=[d,r,c],contrasts=[(d-c)/log(2),(r-c)/log(2),(d-r)/log(2)],degenerate=False)


def selfcheck():
    Fs=[[[2.,.3],[.8,1.5]],[[.7,1.7],[1.3,.4]]];index={'a':0,'b':1};W=[log(.03),log(.97)]
    cases=[['aa','ab','ba','bb','ab','aa'],['ab','aa','bb','ba','aa'],['bb','aa','aa','ab']]
    checked=0
    for words in cases:
        for i,j in pairs(words):
            a=score(words,i,j,Fs,W,index,False);b=score(words,i,j,Fs,W,index,True)
            assert max(abs(x-y) for x,y in zip(a['contrasts'],b['contrasts'],strict=True))<1e-12
            swap=list(words);swap[i],swap[j]=swap[j],swap[i];assert pairs(swap)==pairs(words)
            if not a['degenerate']:
                other=score(swap,i,j,Fs,W,index,True)
                assert all(abs(exp(x)+exp(y)-1)<1e-12 for x,y in zip(a['log_probabilities'],other['log_probabilities'],strict=True))
                reverse=score(words[::-1],len(words)-1-j,len(words)-1-i,Fs,W,index,True)
                assert abs(reverse['log_probabilities'][1]-a['log_probabilities'][1])<1e-12
            independent=score(words,i,j,[[[1.,1.],[1.,1.]]]*2,W,index,False);assert max(map(abs,independent['contrasts']))<1e-12
            checked+=1
    assert checked>=4 and score(['ab','aa','aa','bb'],1,2,Fs,W,index,False)['degenerate']
    # Coarse factors remain identical even with arbitrary style and strength.
    ws=['qa','aa','ab','ay','qb','ba','qy'];p=pairs(ws);assert p
    for i,j in p:
        alt=list(ws);alt[i],alt[j]=alt[j],alt[i]
        flags=[flag(w) for w in ws];assert flags==[flag(w) for w in alt]
        assert previous.uniform.current.parts(flags)==previous.uniform.current.parts([flag(w) for w in alt])
    return dict(adjacent_and_nonadjacent_updates=True,two_style_exact_normalization=True,coarse_layout_current_invariance=True,
                pairing_invariance=True,duplicate_one_state=True,reversible_reversal=True,independence_limit=True)
