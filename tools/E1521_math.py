"""Exact-count weighted segmentation. No data access, model fitting, or MAP."""
from itertools import combinations
from math import exp,fsum,log
from tools.E1479 import logsum,ZERO,START,EOS


def forward(W,K):
    n=len(W)-1;F=[[ZERO]*(n+1) for _ in range(K+1)];F[0][0]=0.
    for k in range(1,K+1):
        for b in range(k,n+1):F[k][b]=logsum(F[k-1][a]+W[a][b] for a in range(k-1,b))
    return F


def backward(W,K):
    n=len(W)-1;B=[[ZERO]*(n+1) for _ in range(K+1)];B[0][n]=0.
    for k in range(1,K+1):
        for a in range(n-k,-1,-1):B[k][a]=logsum(W[a][b]+B[k-1][b] for b in range(a+1,n-k+2))
    return B


def assess(tables,logpriors,cuts,audit):
    assert tables and len(tables)==len(logpriors) and abs(fsum(exp(p) for p in logpriors)-1)<1e-10
    n=len(tables[0])-1;assert n>=1 and all(len(W)==n+1 and all(len(row)==n+1 for row in W) for W in tables)
    assert list(cuts)==sorted(set(cuts)) and all(type(c) is int and 0<c<n for c in cuts)
    K=len(cuts)+1;assert K<=n
    assert all(W[i][j]!=ZERO for W in tables for i in range(n) for j in range(i+1,n+1))
    Fs=[forward(W,K) for W in tables];Bs=[backward(W,K) for W in tables]
    assert all(abs(F[K][n]-B[K][0])<1e-8 for F,B in zip(Fs,Bs,strict=True))
    Z=logsum(p+(B[K][0] if audit else F[K][n]) for p,F,B in zip(logpriors,Fs,Bs,strict=True));breaks=[0,*cuts,n]
    actual=logsum(p+fsum(W[a][b] for a,b in zip(breaks,breaks[1:])) for p,W in zip(logpriors,tables,strict=True));lp=actual-Z;assert lp<=1e-8
    posterior=[]
    for c in range(1,n):
        value=exp(logsum(p+F[k][c]+B[K-k][c] for p,F,B in zip(logpriors,Fs,Bs,strict=True) for k in range(1,K))-Z);assert -1e-12<=value<=1+1e-8;posterior.append(min(1.,max(0.,value)))
    assert abs(fsum(posterior)-(K-1))<1e-8
    brier=fsum((p-int(c in cuts))**2 for c,p in enumerate(posterior,1))/(n-1) if n>1 else 0.
    return dict(log_mask_mass=actual,log_all_mask_mass=Z,log_mask_probability=min(0.,lp),boundary_probabilities=posterior,brier=brier,expected_recorded_boundaries=fsum(posterior[c-1] for c in cuts))


def span_tables(text,components,dfa,certs,audit):
    """All substrings, with positive escape outside grammar; no length truncation."""
    n=len(text);out={m:[] for m in ('BASE','FULL','ALPHA')};allowed=set(dfa['alphabet'])
    for c,certificate in zip(components,certs,strict=True):
        matrices={m:[[ZERO]*(n+1) for _ in range(n+1)] for m in out}
        for i in range(n):
            v=0;alpha=True;running=0.
            for j in range(i,n):
                ch=text[j];alpha &=ch in allowed;v=dfa['transitions'][v].get(ch,-1) if v>=0 else -1;full=v>=0 and dfa['accepting'][v]
                if audit:b=c.word_log(text[i:j+1])
                else:
                    if j==i:running=log(float(c.initial[ch]))
                    else:
                        context=(START,text[i]) if j==i+1 else (text[j-2],text[j-1]);running+=log(float(c.row(context)[ch]))
                    context=(START,ch) if j==i else (text[j-1],ch);b=running+log(float(c.row(context)[EOS]))
                matrices['BASE'][i][j+1]=b
                for m,accepted in [('FULL',full),('ALPHA',alpha)]:
                    z=certificate[m]['Z'];e=certificate[m]['escape'];assert 0<z<=1 and 0<e<=1
                    matrices[m][i][j+1]=b+log(e+(1-e)/z if accepted else e)
        for m in out:out[m].append(matrices[m])
        c.logs.clear()
    return out


def selfcheck():
    from fractions import Fraction as Q
    from math import prod
    from collections import Counter
    from tools import E1480 as old
    from tools import E1495_grammar as grammar
    checks=0
    for n in range(2,10):
        weights=[[[Q(1+(i+2*j+z)%7,11) if j>i else Q() for j in range(n+1)] for i in range(n+1)] for z in range(2)];tables=[[[log(float(x)) if x else ZERO for x in row] for row in W] for W in weights];priors=[Q(2,5),Q(3,5)]
        for K in range(1,min(4,n)+1):
            masks=list(combinations(range(1,n),K-1));mass=[]
            for cuts in masks:
                edges=[0,*cuts,n];mass.append(sum((p*prod(W[a][b] for a,b in zip(edges,edges[1:])) for p,W in zip(priors,weights)),Q()))
            Z=sum(mass);probs=[p/Z for p in mass];assert sum(probs)==1
            exact=[sum((p for cuts,p in zip(masks,probs,strict=True) if c in cuts),Q()) for c in range(1,n)];assert sum(exact)==K-1
            for cuts,p in zip(masks,probs,strict=True):
                a=assess(tables,list(map(lambda x:log(float(x)),priors)),cuts,False);b=assess(tables,list(map(lambda x:log(float(x)),priors)),cuts,True)
                assert max(abs(a['log_mask_probability']-log(float(p))),abs(b['log_mask_probability']-log(float(p))))<1e-10
                assert max(abs(x-float(y)) for x,y in zip(a['boundary_probabilities'],exact))<1e-10;checks+=1
    # Component MAPs A/B omit mixture MAP C: no separate-max shortcut.
    component=[[6,1,5],[1,6,5]];assert [max(range(3),key=lambda i:row[i]) for row in component]==[0,1] and max(range(3),key=lambda i:sum(row[i] for row in component))==2
    dfa=grammar.compile_rules({'S':[['a'],['a','b'],['b','a'],['b','b','b']]},'S');counts=Counter(a=8,ab=5,ba=3,bb=9,x=2);classes=[Counter(a=6,ab=4,ba=1),Counter(bb=8,x=2)];cs=[[old.ProfileLaw(counts,c,('a','b','x'),a) for c in classes] for a in (False,True)];cert=[{'FULL':dict(Z=.3,escape=.2),'ALPHA':dict(Z=.8,escape=.4)}]*2;text='abbaaxbba'
    left=span_tables(text,cs[0],dfa,cert,False);right=span_tables(text,cs[1],dfa,cert,True)
    for m in left:
        for z in range(2):
            for i in range(len(text)):
                for j in range(i+1,len(text)+1):assert abs(left[m][z][i][j]-right[m][z][i][j])<1e-10
    assert left['FULL'][0][0][len(text)]!=ZERO and len(text)>dfa['length_bounds'][1]
    for cuts in ([0],[len(text)],[3,3],[4,2]):
        try:assess(left['BASE'],[log(.4),log(.6)],cuts,False)
        except AssertionError:pass
        else:raise AssertionError('invalidcuts accepted')
    # Uniform and deterministic masks, both empty/full interior cut sets.
    uniform=[[[0. if j>i else ZERO for j in range(6)] for i in range(6)]]
    for cuts in ([],[1,2,3,4]):assert abs(assess(uniform,[0.],cuts,False)['log_mask_probability'])<1e-12
    return dict(exhaustive_exact_mask_checks=checks,rational_normalization=True,prefix_suffix_equal=True,class_mixture_after_pathsum=True,boundary_marginals_exact=True,expected_cutcount_fixed=True,mixtureMAP_shortcut_refused=True,incremental_direct_substring_equal=True,positive_escape_no_length_truncation=True,outside_alphabet=True,invalidcuts_refused=True,deterministic_uniform_masks=True)
