"""Order-blind request construction and explicit adjacency diagnostics."""
from collections import Counter

def bags(rows):
 c=Counter(tuple(sorted(Counter(ord(ch)-0xE000 for ch in r['ciphertext']).items())) for r in rows)
 return [dict(counts=[list(t) for t in b],weight=n) for b,n in sorted(c.items())]

def edges(rows,field):return Counter((a[field],b[field]) for a,b in zip(rows,rows[1:]))

def disruption(original,permuted):
 assert len(original)==len(permuted) and Counter(r['token_id'] for r in original)==Counter(r['token_id'] for r in permuted)
 result=dict(tokens=len(original),moved=sum(a['token_id']!=b['token_id'] for a,b in zip(original,permuted)),adjacent_positions=max(0,len(original)-1))
 for field,label in [('token_id','identity'),('ciphertext','word_value')]:
  a=edges(original,field);b=edges(permuted,field);result[label+'_retained']=sum((a&b).values())
 return result
