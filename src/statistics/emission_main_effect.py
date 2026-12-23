"""Optimized constant outcome biases of unchanged GLOBAL causal rows."""
import math,time
from collections import Counter
from fractions import Fraction as F
import numpy as np
from src.statistics.eligible_line import FrozenRows
from src.statistics.productive_q_words import START,EOS
from src.statistics.word_budget_sampling import ConditionalWordSampler

def table(snapshot,profile):
    law=FrozenRows(snapshot);us=(*snapshot['alphabet'],EOS);gc={tuple(r['context']):r['counts'] for r in snapshot['c2'] if r['role']=='LINE'};cc={tuple(r['context']):r['counts'] for r in profile['c2'] if r['role']=='LINE'};assert cc.keys()<=gc.keys();N=sum(sum(c.values()) for c in gc.values());assert N==snapshot['total'];contexts=sorted(gc);B=[];Y=[];source=[];unit=Counter()
    for h in contexts:
        base=law.first if h==(START,START) else law.row(h);counts=cc.get(h,{});assert all(u in base for u in counts);weight=F(sum(gc[h].values()),N);B.append([float(base.get(u,F(0))) for u in us]);Y.append([counts.get(u,0)+float(20*weight*base.get(u,F(0))) for u in us]);unit.update(counts);source.append(dict(context=list(h),global_events=sum(gc[h].values()),class_events=sum(counts.values()),global_context_weight=str(weight)))
    return dict(outcomes=us,contexts=contexts,base=np.array(B),events=np.array(Y),source_contexts=source,class_unit_counts=dict(sorted(unit.items())),class_events=sum(unit.values()),global_events=N)

def fit(table_record,deadline=None):
    B=table_record['base'];Y=table_record['events'];n=Y.sum(axis=1);target=Y.sum(axis=0);assert np.all(n>0) and np.all(target>0);T=n[:,None]*B;theta=np.zeros(B.shape[1]);trace=[];mask=B>0;previous=-float('inf');done=False
    for iteration in range(1,10001):
        factor=target/T.sum(axis=0);update=np.log(factor);update-=update[-1];theta+=update
        if float(np.max(np.abs(theta)))>40:raise ArithmeticError('Frozen logbias cap')
        T*=factor[None,:];T*= (n/T.sum(axis=1))[:,None];residual=float(np.max(np.abs(T.sum(axis=0)-target)));change=float(np.max(np.abs(update)))
        if iteration%25==0 or (residual<=1e-8 and change<=1e-5):
            probabilities=T/n[:,None];objective=float(np.sum(Y[mask]*np.log(probabilities[mask])));assert objective>=previous-1e-8;previous=objective;trace.append(dict(iteration=iteration,max_margin_residual=residual,max_gauged_log_update=change,objective=objective));
            if deadline is not None and time.monotonic()>deadline:raise TimeoutError('Fitphasecap')
        if residual<=1e-8 and change<=1e-5:done=True;break
    if not done:raise ArithmeticError('Frozen IPFiterationcap')
    bias=[math.exp(float(t)) for t in theta];P=B*np.array(bias)[None,:];P/=P.sum(axis=1)[:,None];frozen_residual=float(np.max(np.abs((n[:,None]*P).sum(axis=0)-target)));assert frozen_residual<=1e-8
    return dict(outcomes=list(table_record['outcomes']),log_bias=theta.tolist(),bias_exact={u:str(F.from_float(v)) for u,v in zip(table_record['outcomes'],bias)},iterations=iteration,max_margin_residual=frozen_residual,max_gauged_log_update=change,target_outcome_margins=target.tolist(),source_contexts=table_record['source_contexts'],class_unit_counts=table_record['class_unit_counts'],class_events=table_record['class_events'],global_events=table_record['global_events'],pseudodata_total=20,trace=trace)

class TiltRows:
    def __init__(self,snapshot,fit):
        self.base=FrozenRows(snapshot);self.glyphs=self.base.glyphs;self.bias={u:F(v) for u,v in fit['bias_exact'].items()};assert set(self.bias)==set((*snapshot['alphabet'],EOS)) and min(self.bias.values())>0 and self.bias[EOS]==1;self.cache={};raw={u:p*self.bias[u] for u,p in self.base.first.items()};z=sum(raw.values());self.first={u:p/z for u,p in raw.items()}
    def row(self,h):
        h=tuple(h)
        if h==(START,START):return self.first
        if h not in self.cache:
            raw={u:p*self.bias[u] for u,p in self.base.row(h).items()};z=sum(raw.values());self.cache[h]={u:p/z for u,p in raw.items()}
        return self.cache[h]

def sampler(law):
    gs=law.glyphs;g=len(gs);first=np.array([float(law.first[u]) for u in gs]);glyph=np.empty((g+2,g,g));space=np.empty((g+2,g));end=np.empty((g+2,g));post=np.empty((g,g))
    for a_i,a in enumerate((START,' ',*gs)):
        for b_i,b in enumerate(gs):
            row=law.row((a,b));glyph[a_i,b_i]=[float(row[u]) for u in gs];space[a_i,b_i]=float(row[' ']);end[a_i,b_i]=float(row[EOS])
    for j,b in enumerate(gs):post[j]=[float(law.row((b,' '))[u]) for u in gs]
    obj=ConditionalWordSampler.__new__(ConditionalWordSampler);obj.setup(gs,first,glyph,space,end,post);return obj

def bootstrap(groups,seed):
    rng=np.random.Generator(np.random.PCG64(seed));ix=rng.integers(0,len(groups),size=(2000,len(groups)));v=np.array([g['gain_bits']/g['glyphs'] for g in groups]);ds=v[ix].mean(axis=1)
    return dict(indices=ix.tolist(),draws=ds.tolist(),summary=dict(mean=float(v.mean()),low=float(np.quantile(ds,.025)),high=float(np.quantile(ds,.975)),negative_groups=int(np.sum(v<0)),pooled_bits_per_glyph=math.fsum(g['gain_bits'] for g in groups)/sum(g['glyphs'] for g in groups),EMISSION_over_GLOBAL_equal_group_bits_per_glyph=math.fsum(g['emission_over_global_bits']/g['glyphs'] for g in groups)/len(groups)))

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_SPECIFIC_PROFILE_ADVANTAGE'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_MAIN_EFFECT_ADVANTAGE'
    return 'UNRESOLVED_AT_REGISTERED_MARGIN'
