"""Nested fitting dictionaries without alphabet repair or key fitting."""
from collections import Counter

def word_counts(rows):
 c=Counter(r['target'] for r in rows)
 return [dict(word=w,count=n) for w,n in sorted(c.items())]

def inaccessible(words,alphabet):
 a=set(alphabet)
 return [r for r in words if not set(r['word'])<=a]

def status(row,policy):
 w=row['outputs'][policy]
 return 'abstained' if w=='<UNK>' else 'correct' if w==row['target'] else 'wrong'

def transitions(old,new,policy):
 assert len(old)==len(new)
 counts={a:{b:0 for b in ['correct','wrong','abstained']} for a in ['correct','wrong','abstained']}
 for a,b in zip(old,new):
  assert a['token_id']==b['token_id'] and a['target']==b['target']
  counts[status(a,policy)][status(b,policy)]+=1
 return counts
