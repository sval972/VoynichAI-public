"""Two-class complete-word mixtures and fixed posterior-count re-estimation."""
from bisect import bisect_right
from math import fsum,log
import numpy as np
from src.statistics.productive_q_words import GenerationCensor

CONTEXTS=tuple((role,b) for role in ('SECOND','INTERIOR','LAST') for b in (False,True))

def forward_backward(emissions,initial,transition):
    e=np.asarray(emissions,dtype=np.float64);n=len(e)
    if e.shape!=(n,2) or np.any(e<=0) or not np.all(np.isfinite(e)):
        raise ValueError('Positive finite two-state emissions required')
    if not n:return dict(alpha=np.empty((0,2)),beta=np.empty((0,2)),gamma=np.empty((0,2)),xi=np.empty((0,2,2)),scales=np.empty(0),nll=0.0,residual=0.0)
    initial=np.asarray(initial,dtype=np.float64);a=np.asarray(transition,dtype=np.float64)
    if np.any(initial<=0) or np.any(a<=0) or abs(fsum(initial)-1)>1e-12 or any(abs(fsum(row)-1)>1e-12 for row in a):
        raise ValueError('Positive normalized state law required')
    alpha=np.empty((n,2));scale=np.empty(n)
    for t in range(n):
        prior=initial if t==0 else alpha[t-1]@a
        raw=prior*e[t];scale[t]=fsum(raw);alpha[t]=raw/scale[t]
    beta=np.ones((n,2))
    for t in range(n-2,-1,-1):beta[t]=a@(e[t+1]*beta[t+1])/scale[t+1]
    gamma=alpha*beta;gamma/=gamma.sum(axis=1)[:,None]
    xi=np.empty((n-1,2,2))
    for t in range(n-1):
        raw=(alpha[t,:,None]*a)*(e[t+1]*beta[t+1])[None,:]
        xi[t]=raw/fsum(raw.flatten())
    residual=max([abs(fsum(r)-1) for r in gamma]+[0.0])
    for t in range(n-1):
        residual=max(residual,float(np.max(np.abs(xi[t].sum(axis=1)-gamma[t]))),float(np.max(np.abs(xi[t].sum(axis=0)-gamma[t+1]))))
    return dict(alpha=alpha,beta=beta,gamma=gamma,xi=xi,scales=scale,
        nll=-fsum(log(s) for s in scale),residual=residual)

class WordClassSequence:
    def __init__(self,vocabulary,kind):
        if kind not in ('IID2','CHAIN2'):raise ValueError('Unknown class writing law')
        self.vocabulary=tuple(tuple(w) for w in vocabulary);self.kind=kind
        if len(set(self.vocabulary))!=len(self.vocabulary):raise ValueError('Duplicate word type')
        self.counts=np.zeros((2,len(CONTEXTS),len(self.vocabulary)),dtype=np.float64)
        self.totals=np.zeros((2,len(CONTEXTS)),dtype=np.float64)
        self.pi_start=np.array([.5,.5]);self.pi_body=np.array([.5,.5]);self.transition=np.full((2,2),.5)
        self.drawcache={}

    def update_totals(self):
        self.totals=np.array([[fsum(row.tolist()) for row in state] for state in self.counts])
        self.drawcache={}

    def initialize(self,sequences):
        starts=np.zeros(2);body=np.zeros(2);trans=np.zeros((2,2))
        for seq in sequences:
            if not seq['word_ids']:continue
            states=[int(z) for z in seq['q_flags']]
            starts[states[0]]+=1
            for t,(w,c,s) in enumerate(zip(seq['word_ids'],seq['contexts'],states)):
                if w<0:raise ValueError('Fitting word absent from vocabulary')
                self.counts[s,c,w]+=1
                if t:body[s]+=1;trans[states[t-1],s]+=1
        self.pi_start=(starts+.5)/(fsum(starts)+1);self.pi_body=(body+.5)/(fsum(body)+1)
        self.transition=(trans+.5)/(trans.sum(axis=1)[:,None]+1) if self.kind=='CHAIN2' else np.tile(self.pi_body,(2,1))
        self.update_totals()

    def emissions(self,seq):
        e=np.empty((len(seq['word_ids']),2))
        for t,(w,c,p) in enumerate(zip(seq['word_ids'],seq['contexts'],seq['base'])):
            if not p>0 or not np.isfinite(p):raise ValueError('Baseline target support failure')
            counts=self.counts[:,c,w] if w>=0 else np.zeros(2)
            e[t]=(counts+20*p)/(self.totals[:,c]+20)
        return e

    def expectation(self,sequences):
        counts=np.zeros_like(self.counts);starts=np.zeros(2);body=np.zeros(2);trans=np.zeros((2,2));losses=[];residual=0.0
        for seq in sequences:
            fb=forward_backward(self.emissions(seq),self.pi_start,self.transition);losses.append(fb['nll']);residual=max(residual,fb['residual'])
            if not seq['word_ids']:continue
            gamma=fb['gamma'];starts+=gamma[0]
            for t,(w,c) in enumerate(zip(seq['word_ids'],seq['contexts'])):
                if w<0:raise ValueError('Fitting vocabulary isolation failed')
                counts[:,c,w]+=gamma[t]
                if t:body+=gamma[t]
            for xi in fb['xi']:trans+=xi
        if residual>1e-10:raise ArithmeticError('Expected-count residual exceeds frozen bound')
        return dict(counts=counts,starts=starts,body=body,trans=trans,nll=fsum(losses),residual=residual)

    def step(self,sequences):
        e=self.expectation(sequences);self.counts=e['counts'];self.update_totals()
        self.pi_start=(e['starts']+.5)/(fsum(e['starts'])+1)
        self.pi_body=(e['body']+.5)/(fsum(e['body'])+1)
        self.transition=(e['trans']+.5)/(e['trans'].sum(axis=1)[:,None]+1) if self.kind=='CHAIN2' else np.tile(self.pi_body,(2,1))
        return dict(before_update_nll=e['nll'],max_expected_count_residual=e['residual'])

    def predict(self,seq):
        emission=self.emissions(seq);prior=self.pi_start.copy();result=[]
        for e in emission:
            density=fsum(prior*e)
            if not density>0 or not np.isfinite(density):raise ValueError('Nonpositive filtered word density')
            posterior=prior*e/density
            result.append(dict(p=density,state_prior=prior.tolist(),state_posterior=posterior.tolist(),state_emissions=e.tolist()))
            prior=posterior@self.transition
        return result

    def snapshot(self):
        return dict(kind=self.kind,pi_start=self.pi_start.tolist(),pi_body=self.pi_body.tolist(),transition=self.transition.tolist(),
            totals=self.totals.tolist(),counts=[dict(state=s,context=c,entries=[[i,float(v)] for i,v in enumerate(self.counts[s,c]) if v>0])
                for s in range(2) for c in range(len(CONTEXTS))])

    @classmethod
    def restore(cls,vocabulary,snapshot):
        model=cls(vocabulary,snapshot['kind'])
        for r in snapshot['counts']:
            for i,v in r['entries']:model.counts[r['state'],r['context'],i]=v
        model.update_totals();model.pi_start=np.array(snapshot['pi_start']);model.pi_body=np.array(snapshot['pi_body']);model.transition=np.array(snapshot['transition'])
        if np.max(np.abs(model.totals-np.array(snapshot['totals'])))>1e-10:raise ValueError('Saved count total mismatch')
        return model

    def draw_word(self,state,context,rng,baseline_sampler,cap=256):
        n=float(self.totals[state,context])
        if n>0 and rng.random()<n/(n+20):
            key=state,context
            if key not in self.drawcache:
                indices=[i for i,v in enumerate(self.counts[state,context]) if v>0]
                values=[float(self.counts[state,context,i]) for i in indices]
                cdf=[fsum(values[:i+1]) for i in range(len(values))];cdf[-1]=n
                if any(b<a for a,b in zip(cdf,cdf[1:])):raise ArithmeticError('Nonmonotone empirical draw CDF')
                self.drawcache[key]=indices,cdf
            indices,cdf=self.drawcache[key];i=bisect_right(cdf,rng.random()*n)
            word=self.vocabulary[indices[i]]
            if len(word)>cap:
                error=GenerationCensor(word[:cap],word[cap],word);error.stage='CLASS_EMPIRICAL';raise error
            return word
        try:return baseline_sampler(rng,cap)
        except GenerationCensor as error:
            error.stage='CLASS_PRIOR_'+str(error.stage);raise

def context_index(role,previous_end,y):return CONTEXTS.index((role,previous_end==y))
