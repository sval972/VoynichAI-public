"""Complete word production with identity operations mixed AFTER event choice."""
from collections import Counter
from math import exp,fsum,isfinite,log
from random import Random
import numpy as np
from src.statistics.factored_vocabulary_kernel import FactoredVocabularyKernel
from src.statistics.shared_vocabulary_reuse import ReuseKernel
from src.statistics.return_hurdle import event_logs
from src.statistics.two_scale_reuse import fit_weights,log_mixture
from src.statistics.vocabulary_tilt import log_sum
from tools.internal_template_pure_helpers import FreshHurdleKernel
from tools import productive_profile_study as old

MODELS=('POOL_BASE','PROFILE_FRESH','POST_EVENT_IDENTITY')

def make_law(row,memory,fit,width,audit=False,edits=True):
    fresh=FactoredVocabularyKernel(row,fit['compiled'],width,audit)
    kernel=ReuseKernel(fresh,memory,fit['light_index'],audit,include_substitutions=edits)
    return FreshHurdleKernel(kernel,fit['vocabulary_offset'],fit['return_offsets'],fit['substitution_weights'],audit)

def component_logs(law,word):
    """Three normalized fullword laws with the SAMEfresh vocabulary/return gate."""
    u=int(word not in law.kernel.stock);pool,inside,outside=law.parts(u);seen=word in pool
    selected=inside if seen else outside
    event=event_logs(inside[0],outside[0],law.return_offsets[u])[0 if seen else 1]
    original=law.kernel.component_logs(word,law.vocabulary_offset);fresh=law.log_probability(word)
    values=[float(original[i]+event-selected[i]) if isfinite(selected[i]) else fresh for i in range(3)]
    assert abs(values[0]-fresh)<1e-10 and isfinite(values[0])
    return np.array(values)

def profile_component_logs(laws,prior,word):
    assert len(laws)==len(prior)==2 and min(prior)>0 and abs(fsum(prior)-1)<1e-12
    values=[component_logs(law,word) for law in laws]
    return np.array([log_sum([log(p)+row[i] for p,row in zip(prior,values)]) for i in range(3)])

def draw_single(law,weights,rng):
    assert len(weights)==3 and min(weights)>=0 and abs(fsum(weights)-1)<1e-12
    u=int(rng.random()<law.kernel.fresh.adjusted(law.vocabulary_offset)[0]);pool,inside,outside=law.parts(u)
    seen=rng.random()<exp(event_logs(inside[0],outside[0],law.return_offsets[u])[0]);selected=inside if seen else outside
    i=rng.choices(range(3),weights=weights,k=1)[0];fallback=not isfinite(selected[i])
    if i==0 or fallback:return law.fresh_draw(u,seen,pool,rng),u,int(seen),i,fallback
    if i==1:return law.edited_draw(u,seen,pool,rng),u,int(seen),i,not bool(law.kernel.edit_totals[u])
    bank=law.kernel.exact[u]
    if not bank:return law.fresh_draw(u,seen,pool,rng),u,int(seen),i,True
    words=sorted(bank);return rng.choices(words,weights=[bank[w] for w in words],k=1)[0],u,int(seen),i,False

def reserve_fit(records,fit,audit=False,budget=lambda:None):
    totals=Counter()
    for r in records:totals[r['group']]+=len(r['text'].split(' '))
    support=dict(groups=len(totals),words=sum(totals.values()));support['passes']=support['groups']>=6 and support['words']>=200
    if not support['passes']:return dict(status='UNASSESSABLE_RESERVE',support=support)
    vectors=[];cases=[];identities=[];page=None
    for r in records:
        if r['page']!=page:rows,memory=old.histories(fit,audit,False);page=r['page']
        for row in rows:row.reset_context()
        words=r['text'].split(' ')
        for j,w in enumerate(words):
            laws=[make_law(row,memory,fit,len(w),audit,True) for row in rows]
            vectors.append(profile_component_logs(laws,fit['mixture_prior'],w));cases.append(dict(weight=1000/totals[r['group']]))
            identities.append([r['page'],r['locus'],j,r['group']])
            for row in rows:row.observe_word(w)
            memory.observe(w,j+1<len(words));budget()
    fitted=fit_weights(cases,vectors,'TWO_SCALE')
    assert len(fitted['trace'])==13 and min(fitted['weights'])>0 and abs(fsum(fitted['weights'])-1)<1e-12
    return dict(status='FINITE_12_UPDATE_MAP',support=support,weights=fitted['weights'],trace=fitted['trace'],records_sha256=old.base.digest(records),event_identity_sha256=old.base.digest(identities),equal_group_word_denominators=dict(totals),component_logs=[[float(x) if isfinite(x) else None for x in v] for v in vectors],case_weights=[c['weight'] for c in cases],weights_scale_per_group=1000,dirichlet_parameters=[2,2,2],new_free_scalars=2,global_optimum_claim=False)

def forecast(records,fit,weights,audit=False,budget=lambda:None):
    page=None;ledger=[];maximum=0.
    for r in records:
        if r['page']!=page:rows,memory=old.histories(fit,audit,True);page=r['page']
        for row in rows:row.reset_context()
        words=r['text'].split(' ')
        for j,w in enumerate(words):
            laws=[make_law(row,memory,fit,len(w),audit,i<2) for i,row in enumerate(rows)]
            vector=profile_component_logs(laws[:2],fit['mixture_prior'],w)
            original=log_sum([log(p)+law.log_probability(w) for p,law in zip(fit['mixture_prior'],laws[:2])])
            maximum=max(maximum,abs(float(vector[0])-original));assert maximum<1e-10
            scores=[laws[2].log_probability(w),float(vector[0]),log_mixture(vector,weights)]
            assert all(isfinite(x) and x<=1e-8 for x in scores)
            ledger.append(dict(locus=r['locus'],position=j,width=len(w),unfamiliar=w not in fit['stock'],scores=[x/log(2) for x in scores],post_components=[float(x) if isfinite(x) else None for x in vector]))
            for row in rows:row.observe_word(w)
            memory.observe(w,j+1<len(words));budget()
    return ledger,maximum

def draw(supplied,fit,weights,model,seed,audit=False,budget=lambda:None):
    assert model in MODELS;page=None;output=[];rng=Random(seed);counts=Counter()
    for r in supplied:
        assert set(r)=={'page','locus','widths'} and r['widths'] and all(type(x)==int and 1<=x<=512 for x in r['widths'])
        assert sum(r['widths'])+len(r['widths'])-1<=512
        if r['page']!=page:rows,memory=old.histories(fit,audit,True);page=r['page']
        for row in rows:row.reset_context()
        words=[]
        for j,width in enumerate(r['widths']):
            index=2 if model=='POOL_BASE' else rng.choices(range(2),weights=fit['mixture_prior'],k=1)[0]
            law=make_law(rows[index],memory,fit,width,audit,model=='POST_EVENT_IDENTITY')
            word,u,seen,operation,fallback=draw_single(law,weights if model=='POST_EVENT_IDENTITY' else [1.,0.,0.],rng)
            assert len(word)==width and (word not in fit['stock'])==bool(u) and (word in memory.word_counts(width))==bool(seen)
            counts['operation_'+str(operation)]+=1;counts['fallbacks']+=int(fallback)
            for row in rows:row.observe_word(word)
            memory.observe(word,j+1<len(r['widths']));words.append(word);budget()
        output.append(' '.join(words))
    return dict(texts=output,operation_counts=dict(counts),seed=seed)
