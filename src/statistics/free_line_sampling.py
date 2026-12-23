"""E1126 exact frozen-law full-line generation, no target templates."""
from fractions import Fraction as F
from src.statistics.productive_q_words import StoppedUnits,START,EOS,integer_cdf,select,bernoulli
from src.statistics.eligible_line import FrozenRows

class LineCensor(Exception):
    def __init__(self,prefix,next_event,stage='event_cap',rejected=None):
        self.prefix=''.join(prefix);self.next_event=next_event;self.stage=stage;self.rejected=list(rejected or [])
        super().__init__('Frozen line generation budget reached: '+stage)
    def record(self):return dict(prefix=self.prefix,next_event=self.next_event,stage=self.stage,rejected_attempts=self.rejected,original_partial=True)
def emit(prefix,u,cap):
    if len(prefix)>=cap:raise LineCensor(prefix,u)
    prefix.append(u)
def word_rows(snapshot):
    lm=StoppedUnits.__new__(StoppedUnits);lm.alphabet=tuple(snapshot['alphabet']);lm.options=(*lm.alphabet,EOS);lm.total=snapshot['total'];lm.forbidden=snapshot['forbidden_first']
    lm.c0={r['role']:r['counts'].copy() for r in snapshot['c0']};lm.c1={(r['role'],r['previous']):r['counts'].copy() for r in snapshot['c1']}
    lm.c2={(r['role'],tuple(r['context'])):r['counts'].copy() for r in snapshot['c2']};lm.cache={};lm.initialcache={};lm.cdfcache={};lm.pcache={}
    return lm
class Picker:
    def __init__(self):self.cdfs={}
    def pick(self,rng,key,items,probabilities):
        if key not in self.cdfs:self.cdfs[key]=(tuple(items),integer_cdf(probabilities))
        items,cdf=self.cdfs[key];return items[select(rng,cdf)]
class ContinuousGenerator(Picker):
    def __init__(self,snapshot):
        super().__init__();self.law=FrozenRows(snapshot);self.alphabet=self.law.glyphs
    def attempt(self,rng,cap=4096):
        us=tuple(self.law.first);u=self.pick(rng,('FIRST',),us,[self.law.first[u] for u in us]);out=[];emit(out,u,cap);context=(START,u)
        while True:
            if context not in self.cdfs:
                row=self.law.row(context);us=tuple(row);self.cdfs[context]=(us,integer_cdf([row[u] for u in us]))
            us,cdf=self.cdfs[context];u=us[select(rng,cdf)]
            if u==EOS:return ''.join(out)
            emit(out,u,cap);context=(context[-1],u)
class ResetGenerator(Picker):
    def __init__(self,snapshot,rho,targets):
        super().__init__();self.lm=word_rows(snapshot);self.alphabet=self.lm.alphabet;self.rho=F(rho);self.targets={k:F(v) for k,v in targets.items()}
        us,ps=self.lm.initial('ALL');mass=sum(p for u,p in zip(us,ps) if u=='q');self.first={}
        if not 0<self.rho<1 or not 0<mass<1:raise ValueError('Frozen proper count/q support required')
        for b,target in self.targets.items():
            if not 0<target<1:raise ValueError('Nontrivial q masses required')
            self.first[b]=(us,tuple(p*(target/mass if u=='q' else (1-target)/(1-mass)) for u,p in zip(us,ps)))
            assert sum(self.first[b][1])==1
    def attempt(self,rng,cap=4096):
        out=[];b='None'
        while True:
            us,ps=self.first[b];u=self.pick(rng,('FIRST',b),us,ps);emit(out,u,cap);context=(START,u)
            while True:
                ps=self.lm.row('ALL',context);u=self.pick(rng,('BODY',context),self.lm.options,ps)
                if u==EOS:break
                emit(out,u,cap);context=(context[-1],u)
            if bernoulli(rng,self.rho):return ''.join(out)
            b=str(out[-1]=='y');emit(out,' ',cap)
def accepted(engine,rng,cap=4096,attempt_cap=500):
    attempts=[]
    for _ in range(attempt_cap):
        try:line=engine.attempt(rng,cap=cap)
        except LineCensor as error:error.rejected=attempts;raise
        attempts.append(line)
        if len(line.split(' '))>=3:return attempts
    raise LineCensor('',None,stage='rejection_budget',rejected=attempts)
