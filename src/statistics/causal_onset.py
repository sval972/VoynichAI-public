"""Causal FIRST/BODY order2 counts with common global backoff and count law."""
import json,math
from collections import Counter,defaultdict
from fractions import Fraction as F
import numpy as np
from src.statistics.productive_q_words import StoppedUnits,START,EOS
from src.statistics.eligible_line import FrozenRows
from src.statistics.word_budget_sampling import ConditionalWordSampler
ROLES=('FIRST','BODY')

class OnsetRows:
    def __init__(self,snapshot,fit_lines):
        lines=[tuple(s) for s in fit_lines];self.global_law=FrozenRows(snapshot);self.glyphs=self.global_law.glyphs;self.first=self.global_law.first;self.options=(*snapshot['alphabet'],EOS)
        rebuilt=StoppedUnits([(s,'LINE') for s in lines],tuple(snapshot['alphabet']),forbidden_first=' ').snapshot()
        assert json.dumps(rebuilt,sort_keys=True)==json.dumps(snapshot,sort_keys=True),'Original GLOBAL count snapshot must reconstruct exactly'
        self.zero={r['role']:r['counts'] for r in snapshot['c0']}['LINE'];self.one={r['previous']:r['counts'] for r in snapshot['c1'] if r['role']=='LINE'};original={tuple(r['context']):Counter(r['counts']) for r in snapshot['c2'] if r['role']=='LINE'};self.counts={r:defaultdict(Counter) for r in ROLES};self.cache={};self.backoff={};self.fit_events=0
        for line in lines:
            context=(START,START);role='FIRST'
            for u in (*line,EOS):
                self.counts[role][context][u]+=1;self.fit_events+=1;context=(context[-1],u)
                if u==' ':role='BODY'
        contexts=set(self.counts['FIRST'])|set(self.counts['BODY']);assert contexts==original.keys()
        for h in contexts:assert self.counts['FIRST'].get(h,Counter())+self.counts['BODY'].get(h,Counter())==original[h]
        assert self.fit_events==snapshot['total']

    def row(self,role,h):
        h=tuple(h);key=(role,h)
        if key not in self.cache:
            if h[-1] not in self.backoff:
                c=self.one.get(h[-1],{});n0=sum(self.zero.values());n1=sum(c.values());self.backoff[h[-1]]={u:(c.get(u,0)+20*F(10*self.zero.get(u,0)+1,10*n0+len(self.options)))/(n1+20) for u in self.options}
            c=self.counts[role].get(h,{});n=sum(c.values());raw={u:(c.get(u,0)+20*self.backoff[h[-1]][u])/(n+20) for u in self.options};allowed=self.glyphs if h[-1]==' ' else self.options;z=sum(raw[u] for u in allowed);p={u:raw[u]/z for u in allowed};assert sum(p.values())==1 and min(p.values())>0;self.cache[key]=p
        return self.cache[key]

    def global_row(self,h):return self.global_law.row(h)
    def snapshot(self):
        return dict(fit_events=self.fit_events,roles={role:[dict(context=list(h),counts=dict(sorted(c.items()))) for h,c in sorted(self.counts[role].items())] for role in ROLES},global_initial_unchanged=True,global_c0_c1_backoff_unchanged=True,strength=20)

class OnsetHarmonics:
    def __init__(self,law):
        self.law=law;self.gs=tuple(law.glyphs);g=len(self.gs);self.first=np.array([float(law.first[u]) for u in self.gs]);post=np.array([[float(law.row('BODY',(b,' '))[u]) for u in self.gs] for b in self.gs]);self.processes={}
        for role in ROLES:
            glyph=np.empty((g+2,g,g));space=np.empty((g+2,g));end=np.empty_like(space)
            for a,previous in enumerate((START,' ',*self.gs)):
                for b,last in enumerate(self.gs):
                    p=law.row(role,(previous,last));glyph[a,b]=[float(p[u]) for u in self.gs];space[a,b]=float(p[' ']);end[a,b]=float(p[EOS])
            obj=ConditionalWordSampler.__new__(ConditionalWordSampler);obj.setup(self.gs,self.first,glyph,space,end,post);self.processes[role]=obj
        self.cache={}
    def word_log(self,k):
        if type(k)!=int or not 1<=k<=64:raise ValueError('Frozen64word bound; no line exclusion')
        if k not in self.cache:
            first=self.processes['FIRST'];body=self.processes['BODY'];g=len(self.gs)
            if k==1:value=first.absorb[:,0].reshape(g+2,g);scale=0.
            else:body.ensure(k-1);value=(first.absorb[:,1:]@body.hs[k-1][1]).reshape(g+2,g);scale=body.scales[k-1]
            assert np.all(value>0);self.cache[k]=math.log(float(self.first@value[0]))+scale
        return self.cache[k]

def raw_score(law,line):
    if not line or line.startswith(' ') or line.endswith(' ') or '  ' in line:raise ValueError('Valid complete line')
    role='FIRST';h=(START,line[0]);initial=math.log(float(law.first[line[0]]));records=[];base=[];new=[];components={r:[] for r in ROLES}
    for i,u in enumerate([*line[1:],EOS]):
        p=law.global_row(h)[u];q=law.row(role,h)[u];lp=math.log(float(p));lq=math.log(float(q));base.append(lp);new.append(lq);components[role].append(lq-lp);records.append(dict(index=i,role=role,context=list(h),unit=u,GLOBAL_probability=str(p),ONSET_probability=str(q),GLOBAL_log_probability=lp,ONSET_log_probability=lq));h=(h[-1],u)
        if u==' ':role='BODY'
    return dict(initial_log_probability=initial,GLOBAL_raw_log_probability=initial+math.fsum(base),ONSET_raw_log_probability=initial+math.fsum(new),FIRST_raw_gain_nats=math.fsum(components['FIRST']),BODY_raw_gain_nats=math.fsum(components['BODY']),events=records)

def bootstrap(groups,seed):
    values=np.array([g['gain_bits']/g['glyphs'] for g in groups]);rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups)));draws=values[indices].mean(axis=1)
    return dict(indices=indices.tolist(),draws=draws.tolist(),summary=dict(mean=float(values.mean()),pooled=math.fsum(g['gain_bits'] for g in groups)/sum(g['glyphs'] for g in groups),negative_groups=int(np.sum(values<0)),low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975))))

def decision(summaries):return 'CAUSAL_ONSET_PREDICTIVE_ADVANTAGE' if len(summaries)==2 and all(s['mean']>.01 and s['low']>0 for s in summaries) else 'ONSET_CRITERION_NOT_MET'
