"""Allocate a segment score to fixed word slots without changing its model."""
import math
from src.statistics.segment_character_prior import START

def decompose(prior,words,order):
    if not isinstance(words,list) or not words or any(type(w) is not str or not w or ' ' in w for w in words):
        raise ValueError('Nonempty words without ASCII spaces required')
    if type(order) is not int or not 0<=order<=prior.model['max_order']:
        raise ValueError('Supported integer context order required')
    history=[START]*order;result=[]
    for index,word in enumerate(words):
        tokens=[prior.codes.get(c,prior.model['unknown']) for c in word]
        tokens.append(prior.codes.get(' ',prior.model['unknown']) if index<len(words)-1 else prior.model['end'])
        values=[];support=dict(SEEN_CONTEXT_AND_EVENT=0,SEEN_CONTEXT_UNSEEN_EVENT=0,UNSEEN_CONTEXT=0)
        for event in tokens:
            context=tuple(history);row=prior.rows.get(context)
            label='UNSEEN_CONTEXT' if row is None else 'SEEN_CONTEXT_AND_EVENT' if row.get(event,0)>0 else 'SEEN_CONTEXT_UNSEEN_EVENT'
            support[label]+=1;values.append(math.log(prior.probability(context,event)))
            if order:history=(history+[event])[-order:]
        result.append(dict(word_index=index,word=word,word_codepoints=len(word),events=len(tokens),log_probability=math.fsum(values),support=support))
    return result
