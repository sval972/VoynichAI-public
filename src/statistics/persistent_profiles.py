"""Annotation-informed fitting profiles; target class integrated, counts common."""
import json,copy,math
from collections import Counter,defaultdict
from fractions import Fraction as F
import numpy as np
from src.statistics.productive_q_words import StoppedUnits,START,EOS
from src.statistics.continuous_line import logsum

def build_profiles(global_snapshot,fit_records,teacher):
    # Only fit_records' group labels are consulted. Query records/labels absent.
    lines=[tuple(r['original_line']) for r in fit_records];rebuilt=StoppedUnits([(line,'LINE') for line in lines],tuple(global_snapshot['alphabet']),forbidden_first=' ').snapshot();assert json.dumps(rebuilt,sort_keys=True)==json.dumps(global_snapshot,sort_keys=True)
    counts={c:defaultdict(Counter) for c in ('A','B')};unknown=defaultdict(Counter);groups={c:set() for c in ('A','B')};unclassified=set()
    for r,line in zip(fit_records,lines):
        label=teacher.get(r['group']);where=counts[label] if label in counts else unknown;groups[label].add(r['group']) if label in groups else unclassified.add(r['group']);h=(START,START)
        for u in (*line,EOS):where[h][u]+=1;h=(h[-1],u)
    original={tuple(r['context']):Counter(r['counts']) for r in global_snapshot['c2'] if r['role']=='LINE'};contexts=set(unknown)|set(counts['A'])|set(counts['B']);assert contexts==original.keys()
    for h in contexts:assert counts['A'].get(h,Counter())+counts['B'].get(h,Counter())+unknown.get(h,Counter())==original[h]
    models={}
    for label in ('A','B'):
        snap=copy.deepcopy(global_snapshot);snap['c2']=[dict(role='LINE',context=list(h),counts=dict(sorted(c.items()))) for h,c in sorted(counts[label].items())];models[label]=snap
    nA=len(groups['A']);nB=len(groups['B']);prior=F(nA+1,nA+nB+2)
    return dict(models=models,prior_A_exact=str(prior),fit_known_groups={c:sorted(gs) for c,gs in groups.items()},unclassified_fit_groups=sorted(unclassified),global_lowerorder_fit_events=global_snapshot['total'],profile_order2_events={c:sum(sum(v.values()) for v in counts[c].values()) for c in counts},unclassified_order2_events=sum(sum(v.values()) for v in unknown.values()),hierarchical_snapshots_common_c0_c1=True)

def raw_score(law,line):
    if not line or line.startswith(' ') or line.endswith(' ') or '  ' in line:raise ValueError('Valid complete line')
    h=(START,line[0]);initial=math.log(float(law.first[line[0]]));records=[];terms=[initial]
    for index,u in enumerate([*line[1:],EOS]):
        p=law.row(h)[u];lp=math.log(float(p));terms.append(lp);records.append(dict(index=index,context=list(h),unit=u,probability=str(p),log_probability=lp));h=(h[-1],u)
    return dict(initial_log_probability=initial,events=records,raw_log_probability=math.fsum(terms))

def mixtures(line_log_probabilities,prior_A):
    prior_A=F(prior_A);assert 0<prior_A<1 and line_log_probabilities;logs=(math.log(float(prior_A)),math.log(float(1-prior_A)));sums=[math.fsum(x[c] for x in line_log_probabilities) for c in ('A','B')];shared=logsum([logs[j]+sums[j] for j in range(2)]);iid=math.fsum(logsum([logs[j]+x[c] for j,c in enumerate(('A','B'))]) for x in line_log_probabilities)
    if len(line_log_probabilities)==1:assert shared==iid
    return dict(GROUP_STYLE=shared,IID_STYLE=iid,posterior_A=math.exp(logs[0]+sums[0]-shared))

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups)));draws={};summary={}
    for c in ('GROUP_over_GLOBAL','GROUP_over_IID','IID_over_GLOBAL'):
        vs=np.array([g['gains_bits'][c]/g['glyphs'] for g in groups]);xs=vs[indices].mean(axis=1);draws[c]=xs.tolist();summary[c]=dict(mean=float(vs.mean()),pooled=math.fsum(g['gains_bits'][c] for g in groups)/sum(g['glyphs'] for g in groups),negative_groups=int(np.sum(vs<0)),low=float(np.quantile(xs,.025)),high=float(np.quantile(xs,.975)))
    return dict(indices=indices.tolist(),draws=draws,summary=summary)

def decision(summaries):
    assert len(summaries)==2
    good=all(s[c]['mean']>margin and s[c]['low']>0 for s in summaries for c,margin in (('GROUP_over_GLOBAL',.01),('GROUP_over_IID',.005)))
    return 'PERSISTENT_PROFILE_PREDICTIVE_ADVANTAGE' if good else 'PROFILE_CRITERION_NOT_MET'
