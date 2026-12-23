"""Pooled latent action choices with all paths and supplied candidate prior.

Known topology/source prior remains supervision. No observed canonical answers
or annotated action paths are accepted by EM fitting.
"""
from collections import Counter,defaultdict
from math import exp,log,isfinite
import numpy as np
from src.statistics.opportunity_abbreviation_channel import fit_choices


class LatentSupportError(ValueError):pass


class LatentAbbreviationChannel:
    def __init__(self,markers):
        self.markers=tuple(tuple(e) for e in markers)
        if len(set(self.markers))!=len(self.markers) or any(len(e)!=3 or e[0]!='MARKED' or not e[1] or not e[2] for e in self.markers):raise ValueError('unique nonempty marked actions required')
        self.by_initial=defaultdict(list)
        for k,e in enumerate(self.markers):self.by_initial[e[1][0]].append(k)
        self.cache={}

    def available(self,word,i):
        return tuple(k for k in self.by_initial.get(word[i],()) if word.startswith(self.markers[k][1],i))

    def choices(self,word,i,theta):
        mask=self.available(word,i);weights=[exp(theta[k]) for k in mask];den=1+sum(weights)
        return mask,((None,word[i],word[i],1/den),)+tuple((k,self.markers[k][1],self.markers[k][2],w/den) for k,w in zip(mask,weights))

    def word_statistics(self,raw,word,theta):
        if not isinstance(raw,str) or not isinstance(word,str) or len(theta)!=len(self.markers) or any(not isfinite(x) or abs(x)>40 for x in theta):raise ValueError('valid strings and bounded finite log weights required')
        if not word:return dict(probability=float(raw==''),mask_counts={},chosen=[0.]*len(theta))
        n=len(word);m=len(raw);f=defaultdict(float);f[0,0]=1.;edges=[]
        for i in range(n):
            mask,choices=self.choices(word,i,theta)
            for j in range(m+1):
                if not f[i,j]:continue
                for k,consumed,emitted,p in choices:
                    if raw.startswith(emitted,j):
                        end=(i+len(consumed),j+len(emitted));f[end]+=f[i,j]*p;edges.append(((i,j),end,k,mask,p))
        q=f[n,m]
        if not q:return dict(probability=0.,mask_counts={},chosen=[0.]*len(theta))
        if q<1e-280:raise FloatingPointError('supported word probability below declared floating precision floor')
        back=defaultdict(float);back[n,m]=1.
        for start,end,k,mask,p in reversed(edges):back[start]+=p*back[end]
        masks=Counter();chosen=np.zeros(len(theta))
        for start,end,k,mask,p in edges:
            weight=f[start]*p*back[end]/q;masks[mask]+=weight
            if k is not None:chosen[k]+=weight
        return dict(probability=q,mask_counts=dict(masks),chosen=[float(x) for x in chosen])

    def observation_statistics(self,raw,candidates,theta):
        if not candidates or len({w for w,p in candidates})!=len(candidates) or any(not isinstance(w,str) or p<=0 or not isfinite(float(p)) for w,p in candidates) or sum(float(p) for w,p in candidates)>1+1e-12:raise ValueError('unique positive source subprobability masses required')
        stats=[(w,float(p),self.word_statistics(raw,w,theta)) for w,p in candidates]
        z=sum(p*s['probability'] for w,p,s in stats)
        if not z:raise LatentSupportError('observation has zero evidence; do not omit it')
        masks=Counter();chosen=np.zeros(len(theta));posterior={}
        for w,p,s in stats:
            mass=p*s['probability']/z
            if not mass:continue
            posterior[w]=mass
            for mask,v in s['mask_counts'].items():masks[mask]+=mass*v
            chosen+=mass*np.asarray(s['chosen'])
        return dict(evidence=z,posterior=posterior,mask_counts=dict(masks),chosen=[float(x) for x in chosen])

    def expectation(self,observations,theta):
        masks=Counter();chosen=np.zeros(len(theta));ll=0.;records=[]
        for raw,count,candidates in observations:
            if count<=0 or not isfinite(float(count)):raise ValueError('positive finite observation count required')
            s=self.observation_statistics(raw,candidates,theta);ll+=float(count)*log(s['evidence'])
            for mask,v in s['mask_counts'].items():masks[mask]+=float(count)*v
            chosen+=float(count)*np.asarray(s['chosen']);records.append(s)
        if not records:raise ValueError('nonempty observation dataset required')
        return dict(mask_counts=dict(masks),chosen=[float(x) for x in chosen],log_likelihood=ll,penalized_objective=ll-sum(x*x for x in theta)/2,records=records)

    def fit(self,observations,iterations=60):
        if not isinstance(iterations,int) or iterations<1:raise ValueError('positive integer EM cap required')
        theta=tuple(0. for _ in self.markers);trace=[]
        current=self.expectation(observations,theta)
        trace.append(dict(iteration=0,theta=theta,log_likelihood=current['log_likelihood'],penalized_objective=current['penalized_objective']))
        for it in range(1,iterations+1):
            fit=fit_choices(current['mask_counts'],current['chosen']);new=tuple(fit['theta']);following=self.expectation(observations,new)
            delta=max([0.]+[abs(a-b) for a,b in zip(new,theta)])
            trace.append(dict(iteration=it,theta=new,log_likelihood=following['log_likelihood'],penalized_objective=following['penalized_objective'],max_theta_change=delta,M_step_gradient=fit['max_abs_gradient'],M_step_iterations=len(fit['trace'])-1))
            theta=new;current=following
        return dict(theta=theta,trace=trace,final_statistics=current,iterations=iterations,parameter_change_at_end=trace[-1]['max_theta_change'],fixed_iteration_budget=True,ridge=1.)
