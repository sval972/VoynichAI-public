"""Normalized tail+totalK law after integrating every possible first word."""
import math
import numpy as np
from src.statistics.productive_q_words import EOS

def project(line):
    words=line.split(' ')
    if len(words)<3 or any(not w for w in words):raise ValueError('Original eligible complete line')
    tail=' '.join(words[1:]);return dict(tail=tail,K=len(words),observed_glyphs=sum(map(len,words[1:])))

def kernel(engine):
    g=engine.g;r0=engine.first@engine.absorb[:g,1:];end=float(engine.first@engine.absorb[:g,0]);assert min(r0)>0 and 0<end<1 and abs(float(r0.sum())+end-1)<=1e-10
    logs=[None]+[engine.word_log(k) for k in range(1,65)]
    return dict(glyphs=list(engine.gs),arrival_mass=r0.tolist(),first_word_end_probability=end,word_count_log_probabilities=logs,arrival_is_NOT_normalized=True,maximum_word_count=64)

def score(law,kernel_record,tail,K):
    if type(K)!=int or not 3<=K<=64 or len(tail.split(' '))!=K-1 or not tail or tail.startswith(' ') or tail.endswith(' ') or '  ' in tail:raise ValueError('Observed noninitial suffix, original totalK')
    arrival=dict(zip(kernel_record['glyphs'],kernel_record['arrival_mass']));mass=arrival[tail[0]];initial=math.log(mass);terms=[initial];events=[];h=(' ',tail[0])
    for index,u in enumerate([*tail[1:],EOS]):
        p=law.row(h)[u];lp=math.log(float(p));events.append(dict(index=index,context=list(h),unit=u,probability=str(p),log_probability=lp));terms.append(lp);h=(h[-1],u)
    raw=math.fsum(terms);normal=kernel_record['word_count_log_probabilities'][K];value=raw-normal
    if value>1e-8:raise ArithmeticError('Observed-record probability aboveone')
    return dict(arrival_mass=mass,arrival_log_mass=initial,events=events,tail_numerator_log_probability=raw,whole_line_count_log_probability=normal,conditional_tail_log_probability=value)

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups)));v=np.array([g['gain_bits']/g['observed_glyphs'] for g in groups]);ds=v[ix].mean(axis=1)
    return dict(indices=ix.tolist(),draws=ds.tolist(),summary=dict(mean=float(v.mean()),low=float(np.quantile(ds,.025)),high=float(np.quantile(ds,.975)),negative_groups=int(np.sum(v<0)),pooled_bits_per_observed_glyph=math.fsum(g['gain_bits'] for g in groups)/sum(g['observed_glyphs'] for g in groups)))

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_ADVANTAGE_IN_NONINITIAL_RECORDS'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_ADVANTAGE_IN_NONINITIAL_RECORDS'
    return 'UNRESOLVED_IN_NONINITIAL_RECORDS'
