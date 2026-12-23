"""Predeclared finite validation controls without model fitting or tuning."""
from collections import Counter
import hashlib,itertools,unicodedata

def select(training_texts,evaluation_texts,group_id,limit=64,min_count=20):
    if type(limit) is not int or limit<1 or type(min_count) is not int or min_count<1:raise ValueError('Positive bounds required')
    counts=Counter(''.join(training_texts));target=Counter(''.join(evaluation_texts));letters=sorted(c for c,n in counts.items() if n>=min_count and target[c]>0 and unicodedata.category(c)[0]=='L');rows=[]
    for a,b in itertools.combinations(letters,2):rows.append(dict(pair=[a,b],selection_digest=hashlib.sha256(('E524_SWAP_SELECTION_V1\0'+group_id+'\0'+a+'\0'+b).encode('utf8')).hexdigest(),training_counts=[counts[a],counts[b]],evaluation_counts=[target[a],target[b]]))
    rows.sort(key=lambda r:(r['selection_digest'],r['pair']))
    return dict(eligible=rows,selected=rows[:limit],no_likelihood_selection=True)
