"""Independent exact rows/direct line score and context-dictionary rendering sum."""
from math import log,exp,fsum,isfinite
from tools.E1112_word_oracle import OraclePrior,S,END
SP=' ';ROLE='LINE'
def add(values):
    values=list(values);m=max(values,default=-float('inf'))
    return m+log(fsum(exp(v-m) for v in values)) if isfinite(m) else m
class LineOracle:
    def __init__(self,lm_snapshot):
        self.prior=OraclePrior(dict(lm=lm_snapshot,words=[]),'q');self.glyphs=tuple(u for u in self.prior.alphabet if u!=SP);self.cache={};self.logs={}
        units,ps=self.prior.first(ROLE);self.first=dict(zip(units,ps));self.initial={u:log(float(p)) for u,p in self.first.items()}
    def row(self,state):
        state=tuple(state)
        if state not in self.cache:
            raw=dict(zip(self.prior.options,self.prior.vector(ROLE,state)));allowed=self.glyphs if state[-1]==SP else self.prior.options
            denominator=sum(raw[u] for u in allowed);self.cache[state]={u:raw[u]/denominator for u in allowed}
        return self.cache[state]
    def rowlog(self,state):
        state=tuple(state)
        if state not in self.logs:self.logs[state]={u:log(float(p)) for u,p in self.row(state).items()}
        return self.logs[state]
    def exact_probability(self,line):
        p=self.first[line[0]];context=(S,line[0])
        for u in line[1:]:p*=self.row(context)[u];context=(context[-1],u)
        return p*self.row(context)[END]
    def full_log_probability(self,line):
        context=(S,line[0]);terms=[self.initial[line[0]]]
        for u in line[1:]:terms.append(self.rowlog(context)[u]);context=(context[-1],u)
        terms.append(self.rowlog(context)[END]);return fsum(terms)
    def predict(self,stream):
        first_context=(S,stream[0]);forward=[{first_context:self.initial[stream[0]]}];edges=[]
        for u in stream[1:]:
            routes=[];next_terms={}
            for context,mass in forward[-1].items():
                direct=self.rowlog(context)[u];direct_context=(context[-1],u)
                spaced=self.rowlog(context)[SP]+self.rowlog((context[-1],SP))[u];space_context=(SP,u)
                for b,new,weight in ((0,direct_context,direct),(1,space_context,spaced)):
                    routes.append((context,new,b,weight));next_terms.setdefault(new,[]).append(mass+weight)
            edges.append(routes);forward.append({state:add(values) for state,values in next_terms.items()})
        backward=[{} for _ in forward];backward[-1]={state:self.rowlog(state)[END] for state in forward[-1]}
        z=add(forward[-1][state]+weight for state,weight in backward[-1].items())
        for i in reversed(range(len(edges))):
            for context in forward[i]:backward[i][context]=add(weight+backward[i+1][new] for old,new,b,weight in edges[i] if old==context)
        assert abs(z-(self.initial[stream[0]]+backward[0][first_context]))<=1e-9
        marginal=[fsum(exp(forward[i][old]+weight+backward[i+1][new]-z) for old,new,b,weight in routes if b==1) for i,routes in enumerate(edges)]
        return dict(log_partition=z,marginals=marginal,expected_words=1+fsum(marginal))
