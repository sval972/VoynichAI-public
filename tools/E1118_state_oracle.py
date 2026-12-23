"""Independent scalar two-state recursion/re-estimation; no production state imports."""
from math import fsum,log

def recurse(emissions,initial,transition):
    n=len(emissions)
    if not n:return dict(alpha=[],beta=[],gamma=[],xi=[],scales=[],nll=0.,residual=0.)
    alpha=[];scales=[]
    for t,e in enumerate(emissions):
        prior=initial if not t else [fsum(alpha[-1][i]*transition[i][j] for i in range(2)) for j in range(2)]
        row=[prior[s]*e[s] for s in range(2)];z=fsum(row)
        assert z>0;scales.append(z);alpha.append([v/z for v in row])
    beta=[[1.,1.] for _ in range(n)]
    for t in reversed(range(n-1)):
        beta[t]=[fsum(transition[i][j]*emissions[t+1][j]*beta[t+1][j] for j in range(2))/scales[t+1] for i in range(2)]
    gamma=[];xi=[]
    for a,b in zip(alpha,beta):
        row=[a[s]*b[s] for s in range(2)];z=fsum(row);gamma.append([v/z for v in row])
    residual=max(abs(fsum(row)-1) for row in gamma)
    for t in range(n-1):
        row=[[alpha[t][i]*transition[i][j]*emissions[t+1][j]*beta[t+1][j] for j in range(2)] for i in range(2)]
        z=fsum(v for r in row for v in r);row=[[v/z for v in r] for r in row];xi.append(row)
        for s in range(2):residual=max(residual,abs(fsum(row[s])-gamma[t][s]),abs(fsum(row[i][s] for i in range(2))-gamma[t+1][s]))
    return dict(alpha=alpha,beta=beta,gamma=gamma,xi=xi,scales=scales,nll=-fsum(log(v) for v in scales),residual=residual)

class ScalarState:
    def __init__(self,vocabulary,kind):
        self.vocabulary=tuple(map(tuple,vocabulary));self.kind=kind
        self.counts=[[{} for _ in range(6)] for _ in range(2)];self.totals=[[0.]*6 for _ in range(2)]
        self.pi_start=[.5,.5];self.pi_body=[.5,.5];self.transition=[[.5,.5],[.5,.5]];self.cache={}
    def normalize(self,starts,body,trans):
        self.pi_start=[(v+.5)/(fsum(starts)+1) for v in starts]
        self.pi_body=[(v+.5)/(fsum(body)+1) for v in body]
        self.transition=[[(v+.5)/(fsum(row)+1) for v in row] for row in trans] if self.kind=='CHAIN2' else [self.pi_body[:],self.pi_body[:]]
        self.totals=[[fsum(d.values()) for d in state] for state in self.counts];self.cache={}
    def initialize(self,sequences):
        starts=[0.,0.];body=[0.,0.];trans=[[0.,0.],[0.,0.]]
        for seq in sequences:
            for t,(w,c,s) in enumerate(zip(seq['word_ids'],seq['contexts'],seq['q_flags'])):
                s=int(s);d=self.counts[s][c];d[w]=d.get(w,0.)+1
                if not t:starts[s]+=1
                else:body[s]+=1;trans[int(seq['q_flags'][t-1])][s]+=1
        self.normalize(starts,body,trans)
    def emissions(self,seq):
        return [[(self.counts[s][c].get(w,0.)+20*p)/(self.totals[s][c]+20) for s in range(2)]
                for w,c,p in zip(seq['word_ids'],seq['contexts'],seq['base'])]
    def step(self,sequences):
        counts=[[{} for _ in range(6)] for _ in range(2)];starts=[0.,0.];body=[0.,0.];trans=[[0.,0.],[0.,0.]];loss=[];residual=0.
        for seq in sequences:
            fb=recurse(self.emissions(seq),self.pi_start,self.transition);loss.append(fb['nll']);residual=max(residual,fb['residual'])
            for t,(w,c) in enumerate(zip(seq['word_ids'],seq['contexts'])):
                for s in range(2):
                    d=counts[s][c];d[w]=d.get(w,0.)+fb['gamma'][t][s]
                    if not t:starts[s]+=fb['gamma'][t][s]
                    else:body[s]+=fb['gamma'][t][s]
                if t:
                    for i in range(2):
                        for j in range(2):trans[i][j]+=fb['xi'][t-1][i][j]
        assert residual<=1e-10
        self.counts=counts;self.normalize(starts,body,trans)
        return dict(before_update_nll=fsum(loss),max_expected_count_residual=residual)
    def predict(self,seq):
        prior=self.pi_start[:];result=[]
        for e in self.emissions(seq):
            p=fsum(prior[s]*e[s] for s in range(2));posterior=[prior[s]*e[s]/p for s in range(2)]
            result.append(dict(p=p,state_prior=prior[:],state_posterior=posterior,state_emissions=e))
            prior=[fsum(posterior[s]*self.transition[s][j] for s in range(2)) for j in range(2)]
        return result
    def snapshot(self):
        return dict(kind=self.kind,pi_start=self.pi_start,pi_body=self.pi_body,transition=self.transition,totals=self.totals,
            counts=[dict(state=s,context=c,entries=[[i,v] for i,v in sorted(self.counts[s][c].items()) if v>0]) for s in range(2) for c in range(6)])
    def draw_word(self,state,context,rng,baseline_sampler,cap=256):
        n=self.totals[state][context]
        if n and rng.random()<n/(n+20):
            key=state,context
            if key not in self.cache:
                items=sorted(self.counts[state][context].items());values=[v for _,v in items]
                cumulative=[fsum(values[:i+1]) for i in range(len(values))];cumulative[-1]=n
                self.cache[key]=items,cumulative
            items,cumulative=self.cache[key];ticket=rng.random()*n
            i=next(i for i,v in enumerate(cumulative) if ticket<v);word=self.vocabulary[items[i][0]]
            if len(word)>cap:
                from tools.E1112_word_oracle import OracleCensor
                raise OracleCensor(word[:cap],word[cap],word,'CLASS_EMPIRICAL')
            return word
        from tools.E1112_word_oracle import OracleCensor
        try:return baseline_sampler(rng,cap)
        except OracleCensor as error:error.stage='CLASS_PRIOR_'+str(error.stage);raise
