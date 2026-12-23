"""Distinct-bag and occurrence scores for a fixed bijective mapping."""
from collections import Counter

def scores(bags,permutation,alphabet,lex):
 assert sorted(permutation)==list(range(len(alphabet)))
 table=str.maketrans({a:alphabet[permutation[i]] for i,a in enumerate(alphabet)})
 hits=[n for bag,n in bags.items() if ''.join(sorted(bag.translate(table))) in lex]
 return dict(types=len(bags),occurrences=sum(bags.values()),type_hits=len(hits),occurrence_hits=sum(hits))

def select_candidate(rows):
 candidates=[r for r in rows if r['stage']=='estimation' and r['budget'] is not None]
 return min(candidates,key=lambda r:(-r['scores']['type_hits'],r['budget'],r['start']))
