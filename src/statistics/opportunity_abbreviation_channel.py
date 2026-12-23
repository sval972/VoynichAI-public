"""Availability-conditioned supervised choices; normalized rational inference.

Literal action has fixed log weight zero. Marked actions have ridge-regularized
weights learned only at opportunities where their expansion matches. Singleton
literal choices contribute no information about competing action weights.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import exp
import numpy as np
from src.statistics.conditional_abbreviation_channel import aligned_events,ConditionalAbbreviationChannel


class ChoiceFitError(RuntimeError):
    def __init__(self,message,trace=None,theta=None):
        super().__init__(message);self.trace=trace;self.theta=theta;self.training_details=None


def objective(theta,mask_counts,chosen,penalty=1.0):
    theta=np.asarray(theta,dtype=float);chosen=np.asarray(chosen,dtype=float)
    if len(theta)!=len(chosen) or penalty<=0 or not np.isfinite(penalty) or not np.all(np.isfinite(theta)) or not np.all(np.isfinite(chosen)) or np.any(chosen<0):raise ValueError('valid finite dimensions/counts and positive ridge required')
    value=float(penalty*np.dot(theta,theta)/2-np.dot(chosen,theta));gradient=penalty*theta-chosen;hessian=np.eye(len(theta))*penalty
    for mask,n in mask_counts.items():
        if n<0 or not np.isfinite(n) or len(set(mask))!=len(mask) or any(not isinstance(i,int) or i<0 or i>=len(theta) for i in mask):raise ValueError('valid opportunity mask/count required')
        if not mask:continue
        ids=np.array(mask,dtype=int);w=np.exp(theta[ids]);den=1+w.sum();p=w/den
        value+=float(n*np.log(den));gradient[ids]+=n*p;hessian[np.ix_(ids,ids)]+=n*(np.diag(p)-np.outer(p,p))
    return value,gradient,hessian


def fit_choices(mask_counts,chosen,iterations=100):
    theta=np.zeros(len(chosen),dtype=float);trace=[]
    for it in range(iterations+1):
        value,g,h=objective(theta,mask_counts,chosen);residual=float(np.max(np.abs(g))) if len(g) else 0.0
        trace.append(dict(iteration=it,theta=tuple(float(x) for x in theta),objective=value,max_abs_gradient=residual))
        if residual<=1e-5:
            weights=tuple(F(max(1,round(exp(float(x))*1000000)),1000000) for x in theta)
            return dict(theta=tuple(float(x) for x in theta),weights=weights,trace=trace,status='pass',max_abs_gradient=residual,ridge=1.0,micro_resolution=1000000)
        if it==iterations:raise ChoiceFitError('Newton iteration cap',trace,tuple(float(x) for x in theta))
        direction=np.linalg.solve(h,-g);slope=float(np.dot(g,direction));assert slope<0
        step=1.0
        for backtrack in range(51):
            trial=theta+step*direction
            if float(np.max(np.abs(trial)))>40:step/=2;continue
            newvalue,_,_=objective(trial,mask_counts,chosen)
            if newvalue<=value+1e-4*step*slope+1e-9:
                theta=trial;trace[-1].update(step=step,backtracks=backtrack);break
            step/=2
        else:raise ChoiceFitError('Newton line-search cap',trace,tuple(float(x) for x in theta))
    raise AssertionError('unreachable')


class OpportunityAbbreviationChannel:
    def __init__(self,markers,variant='OPPORTUNITY_POOL'):
        if variant not in ('OPPORTUNITY_POOL','OPPORTUNITY_POSITION'):raise ValueError('registered variant required')
        self.markers=tuple(tuple(e) for e in markers);self.variant=variant;self.by_initial=defaultdict(list);self.event_index={e:i for i,e in enumerate(self.markers)}
        if len(self.event_index)!=len(self.markers) or any(e[0]!='MARKED' or not e[1] or not e[2] for e in self.markers):raise ValueError('unique nonempty marked actions required')
        for e in self.markers:self.by_initial[e[1][0]].append(e)
        self.fits={};self.training_statistics={}

    def available(self,canonical,position):
        if not 0<=position<len(canonical):raise ValueError('position outside canonical word')
        c=canonical[position]
        return (('LITERAL',c,c),)+tuple(e for e in self.by_initial.get(c,()) if canonical.startswith(e[1],position))

    def fit(self,records):
        if self.fits:raise ValueError('fit once')
        groups={ctx:Counter() for ctx in ('POOL','START','INNER')};chosen={ctx:Counter() for ctx in groups};events=0
        for record in records:
            position=0
            for context,event in aligned_events(record):
                available=self.available(record['dipl'],position);assert event in available
                mask=tuple(self.event_index[e] for e in available[1:])
                for ctx in ('POOL',context):
                    groups[ctx][mask]+=1
                    if event[0]=='MARKED':chosen[ctx][self.event_index[event]]+=1
                position+=len(event[1]);events+=1
            assert position==len(record['dipl'])
        needed=('POOL',) if self.variant=='OPPORTUNITY_POOL' else ('POOL','START','INNER')
        for ctx in needed:
            vector=[chosen[ctx][i] for i in range(len(self.markers))]
            self.training_statistics[ctx]=dict(mask_counts=[dict(marker_indices=list(mask),opportunities=n) for mask,n in sorted(groups[ctx].items())],chosen_marked_counts=vector,total_choice_events=sum(groups[ctx].values()))
            try:self.fits[ctx]=fit_choices(groups[ctx],vector)
            except ChoiceFitError as e:
                e.training_details=dict(context=ctx,markers=self.markers,statistics=self.training_statistics[ctx]);raise
        self.training_events=events;return self

    def choices(self,canonical,position):
        available=self.available(canonical,position);weights=[F(1)]+[self.fits['POOL']['weights'][self.event_index[e]] for e in available[1:]];den=sum(weights,F());p=[w/den for w in weights]
        if self.variant=='OPPORTUNITY_POSITION':
            role='START' if position==0 else 'INNER';weights=[F(1)]+[self.fits[role]['weights'][self.event_index[e]] for e in available[1:]];den=sum(weights,F());p=[(a+w/den)/2 for a,w in zip(p,weights)]
        assert sum(p,F())==1;return tuple(zip(available,p))

    def probability(self,surface,canonical):return ConditionalAbbreviationChannel.probability(self,surface,canonical)

    def model_parameters(self):
        return dict(variant=self.variant,markers=self.markers,training_events=self.training_events,training_statistics=self.training_statistics,fits=self.fits,NumPy_version=np.__version__,literal_reference_weight=1)
