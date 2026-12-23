"""Available spelling rules plus a fixed positive wildcard background.

Literal, background and spelling-rule paths all normalize together. Availability
depends on actual source substrings; prefix sharing alone would be invalid.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import exp,log,isfinite
import numpy as np
from src.statistics.wildcard_abbreviation_channel import LengthOnlyAbbreviationChannel,FiniteLexiconInverse
from src.statistics.latent_abbreviation_channel import LatentSupportError
from src.statistics.opportunity_abbreviation_channel import ChoiceFitError


def rule_objective(theta,contexts,chosen,base_by_remaining):
    theta=np.asarray(theta,dtype=float);chosen=np.asarray(chosen,dtype=float)
    if len(theta)!=len(chosen) or not np.all(np.isfinite(theta)) or not np.all(np.isfinite(chosen)) or np.any(chosen<0):raise ValueError('finite parameter/count dimensions required')
    value=float(np.dot(theta,theta)/2-np.dot(chosen,theta));gradient=theta-chosen;hessian=np.eye(len(theta))
    for (remaining,mask),n in contexts.items():
        if not isinstance(remaining,int) or isinstance(remaining,bool) or remaining not in base_by_remaining or n<0 or not isfinite(float(n)) or len(set(mask))!=len(mask) or any(not isinstance(k,int) or isinstance(k,bool) or not 0<=k<len(theta) for k in mask):raise ValueError('valid fixed-base context/count required')
        base=base_by_remaining[remaining]
        if base<=0 or not isfinite(float(base)):raise ValueError('positive finite fixed base required')
        ids=np.asarray(mask,dtype=int);weights=np.exp(theta[ids]);den=base+weights.sum();p=weights/den
        value+=float(n*np.log(den));gradient[ids]+=n*p;hessian[np.ix_(ids,ids)]+=n*(np.diag(p)-np.outer(p,p))
    return value,gradient,hessian


def fit_rule_choices(contexts,chosen,base_by_remaining,iterations=100):
    theta=np.zeros(len(chosen));trace=[]
    for it in range(iterations+1):
        value,g,h=rule_objective(theta,contexts,chosen,base_by_remaining);residual=float(np.max(np.abs(g))) if len(g) else 0.
        trace.append(dict(iteration=it,theta=theta.tolist(),objective=value,max_abs_gradient=residual))
        if residual<=1e-5:return dict(theta=theta.tolist(),trace=trace,max_abs_gradient=residual,ridge=1.,fixed_base_by_remaining=base_by_remaining)
        if it==iterations:raise ChoiceFitError('fixed-base Newton iteration cap',trace,theta.tolist())
        direction=np.linalg.solve(h,-g);slope=float(np.dot(g,direction));assert slope<0
        step=1.
        for backtrack in range(51):
            trial=theta+step*direction
            if max([0.]+np.abs(trial).tolist())>40:step/=2;continue
            trialvalue,_,_=rule_objective(trial,contexts,chosen,base_by_remaining)
            if trialvalue<=value+1e-4*step*slope+1e-9:
                theta=trial;trace[-1].update(step=step,backtracks=backtrack);break
            step/=2
        else:raise ChoiceFitError('fixed-base Newton line-search cap',trace,theta.tolist())
    raise AssertionError('unreachable')


class SparseSpellingRuleChannel:
    def __init__(self,units,bound,rules=(),background=F(1,1000)):
        wildcard=LengthOnlyAbbreviationChannel(units,bound)
        self.units,self.bound=wildcard.units,bound
        self.rules=tuple(tuple(r) for r in rules)
        if (len(set(self.rules))!=len(self.rules) or any(len(r)!=2 or not isinstance(r[0],str) or not r[0] or len(r[0])>bound or r[1] not in self.units for r in self.rules)):
            raise ValueError('unique (nonempty bounded spelling, known unit) rules required')
        if not isfinite(float(background)) or background<=0:raise ValueError('positive finite wildcard background required')
        self.background=float(background)
        self.base={r:1+len(self.units)*r*self.background for r in range(1,bound+1)}
        self.availability_cache={}

    def availability(self,word):
        if word not in self.availability_cache:
            self.availability_cache[word]=tuple(tuple(k for k,(spelling,unit) in enumerate(self.rules) if word.startswith(spelling,i)) for i in range(len(word)))
        return self.availability_cache[word]

    def signature(self,raw,word):
        return (tuple(sum(1<<j for j,c in enumerate(raw) if c==letter) for letter in word),self.availability(word))

    def word_statistics(self,raw,word,theta):
        if not isinstance(raw,str) or not isinstance(word,str) or len(theta)!=len(self.rules) or any(not isfinite(t) or abs(t)>40 for t in theta):raise ValueError('strings and bounded finite rule log weights required')
        n,m=len(word),len(raw);f=[[0.]*(m+1) for _ in range(n+1)];f[0][0]=1.;edges=[];availability=self.availability(word);weights=[exp(t) for t in theta]
        matches=[tuple((u,len(unit)) for u,unit in enumerate(self.units) if raw.startswith(unit,j)) for j in range(m)]
        for i in range(n):
            remaining=min(self.bound,n-i);mask=availability[i];den=self.base[remaining]+sum(weights[k] for k in mask);context=(remaining,mask)
            for j in range(m):
                value=f[i][j]
                if not value:continue
                if word[i]==raw[j]:
                    probability=1/den;f[i+1][j+1]+=value*probability;edges.append((i,j,i+1,j+1,'L',-1,context,probability))
                for u,size in matches[j]:
                    for length in range(1,remaining+1):
                        probability=self.background/den;f[i+length][j+size]+=value*probability
                        edges.append((i,j,i+length,j+size,'B',u*self.bound+length-1,context,probability))
                for k in mask:
                    spelling,unit=self.rules[k]
                    if raw.startswith(unit,j):
                        end=(i+len(spelling),j+len(unit));probability=weights[k]/den;f[end[0]][end[1]]+=value*probability;edges.append((i,j,*end,'R',k,context,probability))
        q=f[n][m]
        if not q:
            support=FiniteLexiconInverse([word],self.units,self.bound,max_states=max(150000,(n+1)*(m+1)),max_candidates=1).candidates(raw)[0]
            if support:raise FloatingPointError('supported word underflow; not zero evidence')
            return dict(probability=0.,context_counts={},chosen_rules=[0.]*len(theta),chosen_background=[0.]*(len(self.units)*self.bound))
        if q<1e-280:raise FloatingPointError('positive word probability below declared floor')
        back=[[0.]*(m+1) for _ in range(n+1)];back[n][m]=1.
        for i,j,ni,nj,kind,index,ctx,p in reversed(edges):back[i][j]+=p*back[ni][nj]
        contexts=defaultdict(float);rules=[0.]*len(theta);background=[0.]*(len(self.units)*self.bound)
        for i,j,ni,nj,kind,index,ctx,p in edges:
            mass=f[i][j]*p*back[ni][nj]/q
            if not mass:continue
            contexts[ctx]+=mass
            if kind=='R':rules[index]+=mass
            elif kind=='B':background[index]+=mass
        return dict(probability=q,context_counts=dict(contexts),chosen_rules=rules,chosen_background=background)


class SparseRuleDecoder:
    def __init__(self,prior,units,bound,rules=(),background=F(1,1000),max_states=150000,max_candidates=100000):
        prior=tuple(prior)
        if (not prior or len({w for w,p in prior})!=len(prior) or any(not isinstance(w,str) or p<=0 or not isfinite(float(p)) for w,p in prior) or sum(float(p) for w,p in prior)>1+1e-12):raise ValueError('unique positive finite source subprobability masses required')
        self.prior=dict(sorted((w,float(p)) for w,p in prior));self.channel=SparseSpellingRuleChannel(units,bound,rules,background)
        self.inverse=FiniteLexiconInverse(tuple(self.prior),units,bound,max_states=max_states,max_candidates=max_candidates);self.groups={}

    def compile(self,raw):
        if raw not in self.groups:
            words,states=self.inverse.candidates(raw);groups={}
            for word in words:
                signature=self.channel.signature(raw,word)
                if signature not in groups:groups[signature]=dict(representative=word,words=[],prior=0.)
                group=groups[signature];group['words'].append(word);group['prior']+=self.prior[word]
            self.groups[raw]=dict(groups=tuple(groups.values()),states=states,candidates=len(words))
        return self.groups[raw]

    def observation_statistics(self,raw,theta):
        compiled=self.compile(raw);contexts=defaultdict(float);rules=[0.]*len(self.channel.rules);background=[0.]*(len(self.channel.units)*self.channel.bound);posterior={};conditional={};records=[];z=0.
        for group in compiled['groups']:
            stats=self.channel.word_statistics(raw,group['representative'],theta);q=stats['probability'];assert q>0;mass=group['prior']*q;z+=mass;records.append((group,stats,mass))
        if not z:raise LatentSupportError('observation has zero evidence; do not omit it')
        if z<1e-280:raise FloatingPointError('positive evidence below declared floor')
        for group,s,mass in records:
            for word in group['words']:posterior[word]=self.prior[word]*s['probability']/z;conditional[word]=s['probability']
            for ctx,n in s['context_counts'].items():contexts[ctx]+=mass*n/z
            for k,n in enumerate(s['chosen_rules']):rules[k]+=mass*n/z
            for k,n in enumerate(s['chosen_background']):background[k]+=mass*n/z
        return dict(evidence=z,posterior=posterior,conditional_probabilities=conditional,context_counts=dict(contexts),chosen_rules=rules,chosen_background=background,groups=len(records),inverse_states=compiled['states'])

    def expectation(self,observations,theta):
        contexts=defaultdict(float);rules=[0.]*len(theta);ll=0.;records=[]
        for raw,count in observations:
            if count<=0 or not isfinite(float(count)):raise ValueError('positive finite observation counts required')
            stats=self.observation_statistics(raw,theta);ll+=float(count)*log(stats['evidence']);records.append(stats)
            for ctx,n in stats['context_counts'].items():contexts[ctx]+=float(count)*n
            for k,n in enumerate(stats['chosen_rules']):rules[k]+=float(count)*n
        if not records:raise ValueError('nonempty observation dataset required')
        return dict(context_counts=dict(contexts),chosen_rules=rules,log_likelihood=ll,penalized_objective=ll-sum(t*t for t in theta)/2,records=records)

    def fit(self,observations,iterations=60):
        if not isinstance(iterations,int) or isinstance(iterations,bool) or iterations<1:raise ValueError('positive integer EM budget required')
        theta=[0.]*len(self.channel.rules);current=self.expectation(observations,theta)
        trace=[dict(iteration=0,theta=theta,log_likelihood=current['log_likelihood'],penalized_objective=current['penalized_objective'])]
        for it in range(1,iterations+1):
            fit=fit_rule_choices(current['context_counts'],current['chosen_rules'],self.channel.base);new=fit['theta'];following=self.expectation(observations,new)
            delta=max([0.]+[abs(a-b) for a,b in zip(theta,new)])
            trace.append(dict(iteration=it,theta=new,log_likelihood=following['log_likelihood'],penalized_objective=following['penalized_objective'],max_theta_change=delta,M_step_gradient=fit['max_abs_gradient'],M_step_iterations=len(fit['trace'])-1))
            theta=new;current=following
        return dict(theta=theta,trace=trace,final_statistics=current,iterations=iterations,ridge=1.,fixed_background=self.channel.background,parameter_change_at_end=delta)
