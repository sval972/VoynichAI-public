"""Exact marginal laws for E022's fixed finite-population donor references."""
from collections import Counter,defaultdict
from fractions import Fraction
from src.statistics.conditional_similarity import edit_category
END=('equal','one','near')

def law(left,right,same=False):
 a=Counter(left);b=Counter(right);n=sum(a.values());m=sum(b.values())
 if not n or not m:raise ValueError('Empty donor cell')
 if same and (a!=b or n<2):raise ValueError('Same-cell positions require same multiset of at least two occurrences')
 denom=n*(n-1) if same else n*m;counts=[0,0,0]
 for u,nu in a.items():
  for v,nv in b.items():
   weight=nu*(nv-int(same and u==v))
   if weight:counts[edit_category(u,v)]+=weight
 assert sum(counts)==denom and min(counts)>=0
 return {'numerators':counts,'denominator':denom}

def fraction(q):return {'numerator':q.numerator,'denominator':q.denominator,'value':float(q)}
def prob(row,endpoint):
 n=row['numerators'];return Fraction(n[0] if endpoint=='equal' else n[1] if endpoint=='one' else n[0]+n[1],row['denominator'])

def compute(records,cells):
 forms=[tuple(u) for r in records for u in r['units']];cellof={i:c for c,row in enumerate(cells) for i in row['indices']};assert set(cellof)==set(range(len(forms)))
 distributions={};rows=[];offset=0
 for r in records:
  for j in range(len(r['units'])-1):
   a,b=offset+j,offset+j+1;x,y=cellof[a],cellof[b];key=(x,y)
   if key not in distributions:distributions[key]=law([forms[i] for i in cells[x]['indices']],[forms[i] for i in cells[y]['indices']],x==y)
   rows.append({'a':a,'b':b,'group':r['folio_group'],'left_cell':x,'right_cell':y,'observed_category':edit_category(forms[a],forms[b]),**distributions[key]})
  offset+=len(r['units'])
 return rows,len(distributions)

def aggregate(rows):
 groups=defaultdict(list)
 for row in rows:
  assert row['numerators'][row['observed_category']]>0,'Observed category must be attainable'
  groups[row['group']].append(row)
 by={}
 for g,rs in sorted(groups.items()):
  by[g]={'pairs':len(rs),'endpoints':{}}
  for e in END:
   probs=[prob(r,e) for r in rs];observed=[r['observed_category']==0 if e=='equal' else r['observed_category']==1 if e=='one' else r['observed_category']<=1 for r in rs];mutable=[0<p<1 for p in probs];fixedones=sum(p==1 for p in probs);count=sum(observed);expected=sum(probs,Fraction())
   by[g]['endpoints'][e]={'observed_count':count,'expected_count':fraction(expected),'observed_rate':fraction(Fraction(count,len(rs))),'expected_rate':fraction(expected/len(rs)),'residual':fraction((count-expected)/len(rs)),'mutable_pairs':sum(mutable),'constant_zero':sum(p==0 for p in probs),'constant_one':fixedones,'mutable_observed_positives':sum(o and m for o,m in zip(observed,mutable)),'lower_envelope':fraction(Fraction(fixedones,len(rs))),'upper_envelope':fraction(Fraction(fixedones+sum(mutable),len(rs)))}
 ans={'groups':by,'aggregate':{}}
 for weighting in ['equal_group','pair_weighted']:
  ans['aggregate'][weighting]={}
  for e in END:
   values=[(v['pairs'],v['endpoints'][e]) for v in by.values()];total=sum(n for n,x in values);divisor=len(values) if weighting=='equal_group' else total
   def rate(key):return sum((Fraction(x[key]['numerator'],x[key]['denominator'])*(1 if weighting=='equal_group' else n) for n,x in values),Fraction())/divisor
   observed=rate('observed_rate');expected=rate('expected_rate');mut=sum(Fraction(x['mutable_pairs'],n)*(1 if weighting=='equal_group' else n) for n,x in values)/divisor
   ans['aggregate'][weighting][e]={'observed':fraction(observed),'expected':fraction(expected),'residual':fraction(observed-expected),'mutable_fraction':fraction(mut),'lower_envelope':fraction(rate('lower_envelope')),'upper_envelope':fraction(rate('upper_envelope'))}
 ans['support']={e:{key:sum(v['endpoints'][e][key] for v in by.values()) for key in ['mutable_pairs','constant_zero','constant_one','observed_count','mutable_observed_positives']} for e in END};return ans
