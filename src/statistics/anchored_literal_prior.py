"""Finite observed-key preference with explicit oracle anchors and exact scores.

No dictionary, target, teacher, seed or source-text interface. Enumeration has
one common unknown-letter pool; singleton values are supplied key knowledge.
"""
from fractions import Fraction
from itertools import permutations
from math import perm,prod
from src.statistics.exact_char_prior import ExactCharPrior,EOS,UNK

class ProductCountPrior:
    def __init__(self,model):
        checked=ExactCharPrior(model)
        self.order=checked.order;self.outcomes=checked.outcomes;self.V=checked.V;self.counts=checked.counts;self.totals=checked.totals;self.initial=checked.initial();self.factors={}
    def score(self,text):
        if not isinstance(text,str):raise ValueError('Explicit string required')
        context=self.initial;numerators=[];denominators=[]
        for char in [*text,EOS]:
            symbol=char if char in self.outcomes else UNK;edge=(context,symbol)
            if edge not in self.factors:self.factors[edge]=(10*self.counts.get(context,{}).get(symbol,0)+1,10*self.totals.get(context,0)+self.V)
            n,d=self.factors[edge];numerators.append(n);denominators.append(d)
            if self.order:context=(context+(symbol,))[-self.order:]
        return Fraction(prod(numerators),prod(denominators))

def map_space(request):
    units=request.get('units');domains=request.get('domains')
    if not isinstance(units,list) or not units or any(not isinstance(u,str) or not u for u in units):raise ValueError('Nonempty explicit units required')
    if not isinstance(domains,dict) or set(domains)!=set(units):raise ValueError('Exactly observed domains required')
    if request.get('literal_values_distinct') is not True:raise ValueError('Distinct literal model required')
    columns=sorted(domains);known={};unknown=[];pool=None
    for u in columns:
        actions=domains[u]
        if not isinstance(actions,list) or not actions:raise ValueError('Nonempty action domains required')
        if any(not isinstance(a,dict) or set(a)!={'kind','text'} or a['kind']!='LITERAL' or not isinstance(a['text'],str) or len(a['text'])!=1 for a in actions):raise ValueError('One-letter literals only')
        chars=[a['text'] for a in actions]
        if len(set(chars))!=len(chars):raise ValueError('Duplicate domain')
        if len(chars)==1:known[u]=chars[0]
        else:
            values=sorted(chars)
            if pool is not None and values!=pool:raise ValueError('Common unknown pool required')
            pool=values;unknown.append(u)
    if len(set(known.values()))!=len(known):raise ValueError('Supplied anchor collision')
    pool=pool or []
    if set(pool)&set(known.values()):raise ValueError('Unknown pool overlaps supplied anchors')
    return dict(columns=columns,known=known,unknown=unknown,pool=pool,maps=perm(len(pool),len(unknown)) if unknown else 1)

def enumerate_maps(request,max_maps):
    if type(max_maps) is not int or max_maps<1:raise ValueError('Positive integer map cap required')
    space=map_space(request)
    if space['maps']>max_maps:raise ValueError('NOT_RUN_COMBINATORIAL_BUDGET')
    for i,values in enumerate(permutations(space['pool'],len(space['unknown']))):
        mapping={**space['known'],**dict(zip(space['unknown'],values,strict=True))};assignment=[next(j for j,a in enumerate(request['domains'][u]) if a['text']==mapping[u]) for u in space['columns']]
        yield dict(map_index=i,assignment_indices=assignment,observed_key={u:{'kind':'LITERAL','text':mapping[u]} for u in space['columns']},projected_text=''.join(mapping[u] for u in request['units']))

def preference_summary(records,models):
    """Small-case helper; real batches persist every record separately."""
    compiled={k:ProductCountPrior(v) for k,v in models.items()};rows=[];best={};tops={}
    for record in records:
        scores={k:p.score(record['projected_text']) for k,p in compiled.items()};rows.append((record,scores))
        for k,value in scores.items():
            if k not in best or value>best[k]:best[k]=value;tops[k]=[record['map_index']]
            elif value==best[k]:tops[k].append(record['map_index'])
    return rows,best,tops
