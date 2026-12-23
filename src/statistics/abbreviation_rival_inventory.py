"""Literal descriptive abbreviation rivals. Does not modify a corpus or infer sounds."""
from collections import Counter
from fractions import Fraction

MOTIFS=('f','p','te','ke')
ASSIGNMENTS={'A':{'f':'te','p':'ke'},'B':{'f':'ke','p':'te'}}

def occurrences(word, token_index=0):
    if not isinstance(word,str) or any(c not in 'abcdefghijklmnopqrstuvwxyz' for c in word):
        raise ValueError('literal lowercase token required')
    if not isinstance(token_index,int) or token_index<0: raise ValueError('original nonnegative token index required')
    blocked=set()
    for i in range(len(word)-2):
        if word[i]=='c' and word[i+1] in 'tkfp' and word[i+2]=='h': blocked.update(range(i,i+3))
    rows=[]
    for i in range(len(word)):
        for motif in MOTIFS:
            if word.startswith(motif,i):
                end=i+len(motif); left=word[i-1] if i else '<BOS>'; right=word[end] if end<len(word) else '<EOS>'
                rows.append(dict(motif=motif,start=i,end=end,left=left,right=right,joint=left+'|'+right,benched=bool(blocked.intersection(range(i,end))),stratum=('FIRST' if token_index==0 else 'OTHER')+'/'+('START' if i==0 else 'INNER')))
    return rows

def profile(rows):
    out={m:{c:Counter() for c in ('left','right','joint')} for m in MOTIFS}
    for r in rows:
        if not r['benched']:
            for c in ('left','right','joint'):out[r['motif']][c][r[c]]+=1
    return {m:{c:dict(sorted(v.items())) for c,v in d.items()} for m,d in out.items()}

def tv(a,b):
    n=sum(a.values());m=sum(b.values())
    if not n or not m:return None
    return sum((abs(Fraction(a.get(k,0),n)-Fraction(b.get(k,0),m)) for k in set(a)|set(b)),Fraction())/2

def score(profiles,assignment,context):
    parts=[tv(profiles[k][context],profiles[v][context]) for k,v in assignment.items()]
    return None if any(p is None for p in parts) else sum(parts,Fraction())/len(parts)

def fraction_json(value):return None if value is None else [value.numerator,value.denominator]

def counterparts(word, rows, vocabulary):
    out=[]
    for r in rows:
        if r['benched']:continue
        for name,mapping in ASSIGNMENTS.items():
            inverse={v:k for k,v in mapping.items()};direction='expand' if r['motif'] in mapping else 'compress';replacement=(mapping if direction=='expand' else inverse)[r['motif']]
            target=word[:r['start']]+replacement+word[r['end']:]
            out.append(dict(assignment=name,direction=direction,motif=r['motif'],start=r['start'],end=r['end'],replacement=replacement,target=target,target_frequency=vocabulary.get(target,0),hit=target in vocabulary))
    return out

def summarize(token_rows,type_rows,counterpart_rows):
    token=profile(token_rows);types=profile(type_rows)
    strata={s:profile([r for r in token_rows if r['stratum']==s]) for s in ('FIRST/START','FIRST/INNER','OTHER/START','OTHER/INNER')}
    common=[s for s,p in strata.items() if all(sum(p[m]['right'].values()) for m in MOTIFS)]
    scores={weight:{name:{c:fraction_json(score(p,mapping,c)) for c in ('left','right','joint')} for name,mapping in ASSIGNMENTS.items()} for weight,p in (('token',token),('type',types))}
    matched={name:{c:fraction_json(sum((score(strata[s],mapping,c) for s in common),Fraction())/len(common)) if common else None for c in ('left','right','joint')} for name,mapping in ASSIGNMENTS.items()}
    hits={name:{d:dict(opportunities=sum(r['assignment']==name and r['direction']==d for r in counterpart_rows),hits=sum(r['assignment']==name and r['direction']==d and r['hit'] for r in counterpart_rows)) for d in ('expand','compress')} for name in ASSIGNMENTS}
    counts={m:sum(token[m]['right'].values()) for m in MOTIFS}
    forbidden={m:{k:sum(n for v,n in token[m]['right'].items() if (v not in {'o','y','a','c','s'} if k=='outside_published_set' else v==k if k in ('e','d','<EOS>') else v in {'f','p','k','t'})) for k in ('outside_published_set','e','d','gallows','<EOS>')} for m in ('f','p')}
    def lower(x,y):return x is not None and y is not None and Fraction(*x)<Fraction(*y)
    predictions=dict(A_pooled_token_right_TV_lower=lower(scores['token']['A']['right'],scores['token']['B']['right']),A_role_matched_right_TV_lower_with_support=len(common)>=2 and min(counts.values())>=10 and lower(matched['A']['right'],matched['B']['right']),A_expanded_counterpart_hits_greater=hits['A']['expand']['hits']>hits['B']['expand']['hits'])
    return dict(token_profiles=token,type_profiles=types,stratum_profiles=strata,common_support_strata=common,motif_counts=counts,scores=scores,role_matched_scores=matched,counterpart_counts=hits,follower_exceptions=forbidden,predictions=predictions)
