"""Exact count-cap subsets; no symbol identities or plaintext needed for enumeration."""
from collections import Counter

def graph(bags,k):
 observed=set();repeated=set();edges=[set() for _ in range(k)];frequency=Counter()
 for row in bags:
  counts=dict(row['counts']);observed.update(counts)
  for i,n in counts.items():
   frequency[i]+=n*row['weight']
   if n>1:repeated.add(i)
   edges[i].update(j for j in counts if j!=i)
 eligible=sorted(observed-repeated)
 return dict(alphabet_size=k,observed=sorted(observed),repeated=sorted(repeated),eligible=eligible,edges=[sorted(e) for e in edges],frequency=[frequency[i] for i in range(k)])

def enumerate_sets(g,size=5):
 assert size>0;out=[];edge=[set(r) for r in g['edges']]
 def visit(chosen,available):
  if len(chosen)==size:out.append(chosen);return
  if len(chosen)+len(available)<size:return
  for j,x in enumerate(available):visit(chosen+[x],[y for y in available[j+1:] if y not in edge[x]])
 visit([],g['eligible']);return out

def cipher_bags(rows):
 c=Counter(tuple(sorted(Counter(ord(ch)-0xE000 for ch in r['ciphertext']).items())) for r in rows)
 return [dict(counts=[list(x) for x in b],weight=n) for b,n in sorted(c.items())]

def violations(bags,subset):
 subset=set(subset);observed=set();n=occ=types=0
 for row in bags:
  counts=dict(row['counts']);observed.update(counts);n+=row['weight'];bad=sum(counts.get(i,0) for i in subset)>1
  occ+=bad*row['weight'];types+=bad
 return dict(occurrences=n,bag_types=len(bags),violating_occurrences=occ,violating_bag_types=types,missing_members=sorted(subset-observed))
