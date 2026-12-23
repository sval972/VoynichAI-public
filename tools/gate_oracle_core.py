"""Exact coarse-category conditioning of the unchanged finite-neighbor moments."""
from collections import Counter
from math import exp,fsum,isfinite,log
from types import SimpleNamespace
import numpy as np
from src.statistics.factored_word_rows import compile_stock
from src.statistics.shared_vocabulary_reuse import MutationIndex
from src.statistics.vocabulary_tilt import log_sum as lse
from src.statistics.return_hurdle import event_logs
from tools import prefix_near_study as qualified

def restore_prior(saved):
    alphabet=tuple(saved['alphabet']);n=len(alphabet)
    assert n>=2 and alphabet[-1]==' ' and len(set(alphabet))==n
    p=np.array(saved['p'],dtype=float);first=np.array(saved['first_rows'],dtype=float)
    assert p.shape==(n+1,n+1,n) and first.shape==(n+1,n) and np.min(p)>0 and np.max(abs(p.sum(axis=2)-1))<1e-12
    arrays={}
    for k in ('triple_a','triple_b','triple_c','triple_counts','triple_totals'):
        raw=saved[k];arr=np.array(raw)
        assert np.issubdtype(arr.dtype,np.integer),k
        arrays[k]=arr.astype(np.int64)
    assert len({len(arrays[k]) for k in ('triple_a','triple_b','triple_c','triple_counts')})==1
    assert arrays['triple_totals'].shape==(n+1,n+1)
    assert all(np.min(arrays[k],initial=0)>=0 for k in arrays)
    assert np.max(arrays['triple_a'],initial=0)<=n and np.max(arrays['triple_b'],initial=0)<=n and np.max(arrays['triple_c'],initial=0)<n
    reconstructed=np.zeros((n+1,n+1),dtype=np.int64)
    np.add.at(reconstructed,(arrays['triple_a'],arrays['triple_b']),arrays['triple_counts'])
    assert np.array_equal(reconstructed,arrays['triple_totals'])
    p.flags.writeable=False;first.flags.writeable=False
    for arr in arrays.values():arr.flags.writeable=False
    return SimpleNamespace(alphabet=alphabet,index={c:i for i,c in enumerate(alphabet)},start=n,p=p,first_rows=first,**arrays)

def restore_fit(saved,audit=False):
    prior=restore_prior(saved['prior']);profiles=[restore_prior(x) for x in saved['profiles']]
    assert len(profiles)==2 and all(p.alphabet==prior.alphabet for p in profiles)
    stock=frozenset(saved['stock']);assert len(stock)==len(saved['stock']) and all(w and len(w)<=512 and set(w)<=set(prior.alphabet[:-1]) for w in stock)
    weights=saved['mixture_prior'];assert len(weights)==2 and min(weights)>0 and abs(fsum(weights)-1)<1e-12
    assert len(saved['return_offsets'])==2 and all(isfinite(x) for x in [saved['vocabulary_offset']]+saved['return_offsets'])
    assert len(saved['substitution_weights'])==3 and min(saved['substitution_weights'])>0 and abs(fsum(saved['substitution_weights'])-1)<1e-12
    return dict(prior=prior,profiles=profiles,stock=stock,mixture_prior=list(weights),vocabulary_offset=saved['vocabulary_offset'],return_offsets=list(saved['return_offsets']),substitution_weights=list(saved['substitution_weights']),compiled=compile_stock(stock,prior.alphabet),light_index=MutationIndex(stock,prior.alphabet,audit))

def class_log_mass(law,unknown,seen):
    fresh=law.kernel.fresh;a,b=fresh.log_known,fresh.log_unknown+law.vocabulary_offset
    gate=(b if unknown else a)-lse([a,b])
    if not isfinite(gate):return -float('inf')
    pool,inside,outside=law.parts(unknown)
    return gate+event_logs(inside[0],outside[0],law.return_offsets[unknown])[0 if seen else 1]

def component_table(laws,donors,previous,width,letters,audit=False):
    """No current target word/category is accepted by this interface."""
    assert len(laws)==3 and all(len(w)==width and n>0 for w,n in list(donors.items())+list(previous.items()))
    pools=[(frozenset(law.kernel.exact[0]),frozenset(law.kernel.exact[1])) for law in laws]
    assert pools[0]==pools[1]==pools[2] and all(law.kernel.stock==laws[0].kernel.stock for law in laws)
    logclasses=np.array([[class_log_mass(law,c//2,bool(c%2)) for c in range(4)] for law in laws])
    assert max(abs(fsum(exp(x) for x in row)-1) for row in logclasses)<1e-8
    lognumerators=np.full((3,4,3),-np.inf);components=np.zeros((3,4));calls=0
    if not audit:
        coefficients=Counter()
        for donor,n in donors.items():
            for word in qualified.neighbors(donor,letters):coefficients[word]+=n
        union=sorted(set(coefficients)|set(donors)|set(previous))
        candidates=[(w,(coefficients[w],donors[w],previous[w])) for w in union]
    else:candidates=None
    for li,law in enumerate(laws):
        terms=[[[] for _ in range(3)] for _ in range(4)];ordinary=[[] for _ in range(3)]
        def add(word,metric,n):
            nonlocal calls
            value=float(law.log_probability(word));calls+=1
            unknown=int(word not in law.kernel.stock);category=2*unknown+int(word in pools[li][unknown])
            ordinary[metric].append(n*exp(value));terms[category][metric].append(log(n)+value)
        if audit:
            for donor,n in sorted(donors.items()):
                for position in range(width):
                    for char in reversed(letters):
                        if char!=donor[position]:add(donor[:position]+char+donor[position+1:],0,n)
            for metric,counts in ((1,donors),(2,previous)):
                for word,n in sorted(counts.items()):add(word,metric,n)
        else:
            for word,weights in candidates:
                value=float(law.log_probability(word));calls+=1
                unknown=int(word not in law.kernel.stock);category=2*unknown+int(word in pools[li][unknown])
                for metric,n in enumerate(weights):
                    if n:ordinary[metric].append(n*exp(value));terms[category][metric].append(log(n)+value)
        components[li,:3]=[fsum(x) for x in ordinary];components[li,3]=law.kernel.fresh.adjusted(law.vocabulary_offset)[0]
        for c in range(4):
            for k in range(3):lognumerators[li,c,k]=lse(terms[c][k])
    return components,lognumerators,logclasses,pools[0],calls

def condition_table(components,lognumerators,logclasses,log_weights):
    indices=((0,1),(0,1),(0,1),(2,));ordinary=np.zeros((4,4));conditional=np.zeros((4,4,4));masses=np.zeros((4,4));logmasses=np.full((4,4),-np.inf);positive=np.zeros((4,4),dtype=bool)
    for mi,ix in enumerate(indices):
        ws=log_weights[mi];assert len(ws)==len(ix) and abs(fsum(exp(w) for w in ws)-1)<1e-12
        ordinary[mi]=np.array([fsum(exp(w)*components[li,k] for li,w in zip(ix,ws)) for k in range(4)])
        for c in range(4):
            denominator=lse([w+logclasses[li,c] for li,w in zip(ix,ws)])
            if not isfinite(denominator):continue
            positive[mi,c]=True;masses[mi,c]=exp(denominator);logmasses[mi,c]=denominator
            for k in range(3):
                numerator=lse([w+lognumerators[li,c,k] for li,w in zip(ix,ws)])
                conditional[mi,c,k]=exp(numerator-denominator) if isfinite(numerator) else 0.
            conditional[mi,c,3]=c//2
    normalization=max(abs(fsum(row)-1) for row in masses)
    identity=max(abs(fsum(masses[m,c]*conditional[m,c,k] for c in range(4))-ordinary[m,k]) for m in range(4) for k in range(4))
    assert normalization<1e-8 and identity<1e-8 and np.all(np.isfinite(ordinary)) and np.all(np.isfinite(conditional)) and min(ordinary.ravel())>=0
    return ordinary,conditional,masses,logmasses,positive,normalization,identity

def select_category(conditional,logmasses,positive,category):
    assert isinstance(category,int) and 0<=category<4 and all(positive[:,category]),'Observed category has zero model mass'
    assert np.all(np.isfinite(logmasses[:,category]))
    return conditional[:,category,:],logmasses[:,category]
