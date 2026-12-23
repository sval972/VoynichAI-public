"""E184 fixed generated cases and unique typed allocations; no manuscript I/O."""
import math,itertools
from src.statistics.page_allocation_controls import unique_binary_allocations

def additional_cases():
 cases=[]
 for name,words in [('unequal_pages',list('aaaaabbb')),('two_folds',list('aabbaabb')),('rare_base',list('aaabbbab')),('trinary',list('aabbcc'))]:
  rows=[]
  for i,w in enumerate(words):
   if name=='unequal_pages':p='p0' if i<3 else ('p1' if i==3 else 'p2');g='g0';fold=0
   elif name=='trinary':p='p'+str(i//3);g='g0';fold=0
   else:p='p'+str(i//2);g='g'+str(i//4);fold=i//4 if name=='two_folds' else 0
   b=(-math.log2(.25 if (w=='a')==(fold==0) else .75)) if name=='two_folds' else (9000. if w=='a' else 1.) if name=='rare_base' else math.log2(3.) if name=='trinary' else 1.
   rows.append(dict(page=p,folio_group=g,fold=fold,token=w,base_nll_bits=b))
  cases.append(dict(name=name,slots=rows))
 return cases

def extra_allocations(case,scope):
 rows=case['slots']
 if case['name']!='trinary':yield from unique_binary_allocations(rows,scope);return
 words=sorted(set(itertools.permutations([z['token'] for z in rows])))
 for assigned in words:
  donors={w:iter([i for i,z in enumerate(rows) if z['token']==w]) for w in set(assigned)};yield [next(donors[w]) for w in assigned]

