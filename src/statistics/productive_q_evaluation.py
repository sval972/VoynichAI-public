"""Fixed E1112 scoring and joint-generation summaries, with no corpus I/O."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import fsum,log2
import random

MODELS=('RAW','RAW_QY','WORD_Q','LOCAL_Q')
CONTRASTS={'local_over_rawqy':('RAW_QY','LOCAL_Q'),'local_over_word':('WORD_Q','LOCAL_Q'),
           'local_over_raw':('RAW','LOCAL_Q')}

def bits(p):
    p=F(p)
    if p<=0:raise ValueError('Positive full-word probability required')
    return log2(p.denominator)-log2(p.numerator)

def score_summary(predictions):
    grouped=defaultdict(list)
    for r in predictions:grouped[r['group']].append(r)
    groups=[]
    for group,rows in sorted(grouped.items()):
        if len({r['fold'] for r in rows})!=1:raise ValueError('Physical group crosses evaluation folds')
        losses={m:fsum(bits(r['p'][m]) for r in rows)/len(rows) for m in MODELS}
        groups.append(dict(group=group,fold=rows[0]['fold'],n=len(rows),losses=losses,
            gains={name:losses[a]-losses[b] for name,(a,b) in CONTRASTS.items()}))
    result=dict(n=len(predictions),groups=groups,
        token_losses={m:fsum(bits(r['p'][m]) for r in predictions)/len(predictions) for m in MODELS},
        group_losses={m:fsum(g['losses'][m] for g in groups)/len(groups) for m in MODELS},gains={})
    rng=random.Random(1112);draws={name:[] for name in CONTRASTS}
    for _ in range(2000):
        sample=[groups[rng.randrange(len(groups))] for _ in groups]
        for name in CONTRASTS:draws[name].append(fsum(g['gains'][name] for g in sample)/len(groups))
    for name,(a,b) in CONTRASTS.items():
        values=sorted(draws[name])
        def quantile(q):
            location=q*1999;i=int(location)
            return values[i]+(location-i)*(values[i+1]-values[i])
        result['gains'][name]=dict(equal_group=result['group_losses'][a]-result['group_losses'][b],
            token=result['token_losses'][a]-result['token_losses'][b],low=quantile(.025),high=quantile(.975))
    return result

def generation_metrics(lines,q_unit,y_unit,native_group_words):
    grouped=defaultdict(list);counts=Counter();censors=[]
    for line in lines:
        if line.get('censor'):censors.append(dict(locus=line['locus'],group=line['group'],**line['censor']))
        previous=line['first_supplied']
        for word in line['generated_words']:
            word=tuple(word);b=previous[-1]==y_unit;q=word[0]==q_unit
            counts[b,q]+=1;grouped[line['group']].append(word);previous=word
    support={b:sum(n for (flag,q),n in counts.items() if flag==b) for b in (False,True)}
    rates={str(b):counts[b,True]/support[b] if support[b] else None for b in (False,True)}
    delta=rates['True']-rates['False'] if all(support.values()) else None
    groups=[]
    for group,nativewords in sorted(native_group_words.items()):
        generated=grouped[group]
        native=1-len(set(nativewords))/len(nativewords)
        reuse=1-len(set(generated))/len(generated) if generated else None
        groups.append(dict(group=group,n=len(generated),expected_n=len(nativewords),types=len(set(generated)),
            reuse=reuse,native_reuse=native,absolute_error=abs(reuse-native) if reuse is not None else None))
    return dict(q_counts=[dict(previous_y=b,q=q,n=n) for (b,q),n in sorted(counts.items())],
        q_rates=rates,q_delta=delta,groups=groups,censors=censors,
        mean_absolute_reuse_error=fsum(g['absolute_error'] for g in groups)/len(groups) if all(g['absolute_error'] is not None for g in groups) else None,
        complete=not censors and all(g['n']==g['expected_n'] for g in groups))
