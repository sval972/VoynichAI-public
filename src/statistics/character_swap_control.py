"""Fixed finite equal-length controls, not a proposed manuscript cipher."""
from collections import Counter
import hashlib,itertools,unicodedata

def plan(segments,limit=64,min_training_count=20):
    if type(limit) is not int or limit<1 or type(min_training_count) is not int or min_training_count<1:
        raise ValueError('Positive integer bounds required')
    groups=sorted({r['group_id'] for r in segments});result=[]
    for group in groups:
        training=[r for r in segments if r['group_id']!=group];evaluation=[r for r in segments if r['group_id']==group]
        counts=Counter(''.join(r['text'] for r in training));target=Counter(''.join(r['text'] for r in evaluation))
        letters=sorted(c for c,n in counts.items() if n>=min_training_count and target[c]>0 and unicodedata.category(c).startswith('L'))
        eligible=[]
        for a,b in itertools.combinations(letters,2):
            digest=hashlib.sha256(('E524_SWAP_SELECTION_V1\0'+group+'\0'+a+'\0'+b).encode('utf8')).hexdigest()
            eligible.append(dict(pair=[a,b],selection_digest=digest,training_counts=[counts[a],counts[b]],evaluation_counts=[target[a],target[b]]))
        eligible.sort(key=lambda r:(r['selection_digest'],r['pair']))
        result.append(dict(group_id=group,training_segment_ids=[r['segment_index'] for r in training],evaluation_segment_ids=[r['segment_index'] for r in evaluation],eligible_pairs=eligible,selected_pairs=eligible[:limit],group_role='ALREADY_EXPOSED_PRIOR_TRAIN_INTERNAL_GROUP_CONTROL',not_fresh_validation=True))
    return result

def swap_literal(text,pair):
    if type(text) is not str or not isinstance(pair,(list,tuple)) or len(pair)!=2 or any(type(c) is not str or len(c)!=1 for c in pair) or pair[0]==pair[1]:
        raise ValueError('Two distinct literal codepoints required')
    mapping={pair[0]:pair[1],pair[1]:pair[0]}
    return ''.join(mapping.get(c,c) for c in text)
