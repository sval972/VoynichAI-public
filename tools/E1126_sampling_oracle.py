"""Independent exact row equations and seeded integer-choice line replay."""
from fractions import Fraction as F
from tools.E1112_word_oracle import OraclePrior,S,END,choose,decision
from tools.E1124_line_oracle import LineOracle
class OracleLineCensor(Exception):
    def __init__(self,prefix,next_event,stage='event_cap',rejected=None):
        self.prefix=''.join(prefix);self.next_event=next_event;self.stage=stage;self.rejected=list(rejected or [])
    def record(self):return dict(prefix=self.prefix,next_event=self.next_event,stage=self.stage,rejected_attempts=self.rejected,original_partial=True)
def append_checked(prefix,event,cap):
    if len(prefix)==cap:raise OracleLineCensor(prefix,event)
    prefix.append(event)
class OracleContinuous:
    def __init__(self,snapshot):self.law=LineOracle(snapshot);self.cache={}
    def attempt(self,rng,cap=4096):
        symbols=tuple(self.law.first);probs=tuple(self.law.first.values());first=choose(rng,symbols,probs,self.cache,('FIRST',));events=[first];state=(S,first)
        if cap<1:raise OracleLineCensor('',first)
        while True:
            row=self.law.row(state);event=choose(rng,tuple(row),tuple(row.values()),self.cache,state)
            if event==END:return ''.join(events)
            append_checked(events,event,cap);state=(state[-1],event)
class OracleReset:
    def __init__(self,snapshot,rho,targets):
        self.prior=OraclePrior(dict(lm=snapshot,words=[]),'q');self.rho=F(rho);self.cache={};self.initial={}
        units,ps=self.prior.first('ALL');q=sum(p for u,p in zip(units,ps) if u=='q')
        for k,v in targets.items():
            v=F(v);self.initial[k]=(units,tuple(p*v/q if u=='q' else p*(1-v)/(1-q) for u,p in zip(units,ps)));assert sum(self.initial[k][1])==1
    def attempt(self,rng,cap=4096):
        events=[];prior_end='None'
        while True:
            us,ps=self.initial[prior_end];first=choose(rng,us,ps,self.cache,('FIRST',prior_end));append_checked(events,first,cap);state=(S,first)
            while True:
                event=choose(rng,self.prior.options,self.prior.vector('ALL',state),self.cache,('BODY',state))
                if event==END:break
                append_checked(events,event,cap);state=(state[-1],event)
            if decision(rng,self.rho):return ''.join(events)
            prior_end=str(events[-1]=='y');append_checked(events,' ',cap)
def accepted_oracle(engine,rng,cap=4096,attempt_cap=500):
    rejected=[]
    while len(rejected)<attempt_cap:
        try:line=engine.attempt(rng,cap)
        except OracleLineCensor as error:error.rejected=rejected;raise
        rejected.append(line)
        if line.count(' ')>=2:return rejected
    raise OracleLineCensor('',None,'rejection_budget',rejected)
