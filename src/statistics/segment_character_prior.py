"""Finite-alphabet character probabilities with explicit segment boundaries.

Unseen codepoints collapse to one UNK category; scores therefore describe this
declared category view, not an exact probability for arbitrary Unicode text.
"""
from collections import Counter,defaultdict
from functools import lru_cache
import math

START=-1

def fit(texts,max_order=5,alpha=0.5,tau=5.0):
    if not isinstance(texts,list) or not texts or any(type(t) is not str for t in texts):
        raise ValueError('A nonempty list of literal segment strings is required')
    if type(max_order) is not int or not 0<=max_order<=8:
        raise ValueError('Order must be an integer from zero through eight')
    if type(alpha) not in (int,float) or type(tau) not in (int,float) or not math.isfinite(alpha) or not math.isfinite(tau) or min(alpha,tau)<=0:
        raise ValueError('Finite positive smoothing parameters required')
    alphabet=sorted(set(''.join(texts)));codes={c:i for i,c in enumerate(alphabet)};end=len(alphabet);unknown=end+1;counts=defaultdict(Counter)
    for text in texts:
        history=[START]*max_order
        for event in [codes[c] for c in text]+[end]:
            for width in range(max_order+1):
                context=tuple(history[-width:]) if width else ()
                counts[context][event]+=1
            if max_order:history=(history+[event])[-max_order:]
    return dict(format='SEGMENT_CHARACTER_BACKOFF_V1',alphabet=alphabet,end=end,unknown=unknown,start=START,max_order=max_order,alpha=float(alpha),tau=float(tau),training_segments=len(texts),training_codepoints=sum(map(len,texts)),rows=[dict(context=list(k),counts=[[v,n] for v,n in sorted(row.items())]) for k,row in sorted(counts.items())],no_cross_segment_history=True,unseen_codepoints_collapsed=True)

class Prior:
    def __init__(self,model):
        self.model=model;self.codes={c:i for i,c in enumerate(model['alphabet'])};self.V=len(self.codes)+2
        self.rows={tuple(r['context']):dict(r['counts']) for r in model['rows']};self.totals={k:sum(v.values()) for k,v in self.rows.items()}
        self._probability=lru_cache(maxsize=200000)(self._probability_uncached)

    def _probability_uncached(self,context,event):
        row=self.rows.get(context,{})
        if not context:
            return (row.get(event,0)+self.model['alpha'])/(self.totals[()]+self.model['alpha']*self.V)
        lower=self._probability(context[1:],event)
        return (row.get(event,0)+self.model['tau']*lower)/(self.totals.get(context,0)+self.model['tau'])

    def probability(self,context,event):
        if not isinstance(context,(tuple,list)) or len(context)>self.model['max_order'] or any(type(c) is not int or not -1<=c<self.V for c in context) or type(event) is not int or not 0<=event<self.V:
            raise ValueError('Declared context and predicted category required')
        return self._probability(tuple(context),event)

    def score(self,text,order):
        if type(text) is not str or type(order) is not int or not 0<=order<=self.model['max_order']:
            raise ValueError('Literal text and supported integer order required')
        encoded=[self.codes.get(c,self.model['unknown']) for c in text];history=[START]*order;logs=[]
        for event in encoded+[self.model['end']]:
            logs.append(math.log(self._probability(tuple(history),event)))
            if order:history=(history+[event])[-order:]
        return dict(log_probability=sum(logs),events=len(logs),codepoints=len(text),unknown_occurrences=sum(c==self.model['unknown'] for c in encoded),mean_log_probability=sum(logs)/len(logs),order=order)
