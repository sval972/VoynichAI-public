"""Fraction Gauss-Jordan witness."""
from fractions import Fraction as F
import itertools

def rref(rows,n):
 a=[[F(x)for x in r]for r in rows];assert all(len(r)==n for r in a);piv=[];k=0
 for col in range(n):
  pick=next((i for i in range(k,len(a))if a[i][col]),None)
  if pick is None:continue
  a[k],a[pick]=a[pick],a[k];v=a[k][col];a[k]=[x/v for x in a[k]]
  for i in range(len(a)):
   if i!=k and a[i][col]:
    v=a[i][col];a[i]=[x-v*y for x,y in zip(a[i],a[k])]
  piv.append(col);k+=1
 return a[:k],piv

def null(rows,n):
 a,piv=rref(rows,n);out=[]
 for free in range(n):
  if free in piv:continue
  v=[F(0)]*n;v[free]=F(1)
  for row,p in zip(a,piv):v[p]=-row[free]
  out.append(v)
 return out

def calculate(profiles,levels):
 cols=[f+':'+v for f in ['H','L','I']for v in levels[f]];n=len(cols)
 def row(profile):return[int(c in [f+':'+v for f,v in zip(['H','L','I'],profile)])for c in cols]
 active=[p['profile']for p in profiles if p['groups']];rows=[row(p)for p in active];basis=null(rows,n);rank=len(rref(rows,n)[1]);contrasts=[]
 for field in ['H','L','I']:
  for left,right in itertools.combinations(levels[field],2):
   v=[F(0)]*n;v[cols.index(field+':'+left)]=F(1);v[cols.index(field+':'+right)]=-F(1);ok=all(sum(x*y for x,y in zip(v,b))==0 for b in basis);contrasts.append(dict(field=field,left=left,right=right,estimable=ok))
 complete=[row(p)for p in itertools.product(*(levels[f]for f in ['H','L','I']))];full_rank=len(rref(complete,n)[1]);aug=[];work=rows[:];current=rank
 for profile,r in zip(itertools.product(*(levels[f]for f in ['H','L','I'])),complete):
  nr=len(rref(work+[r],n)[1])
  if nr>current:aug.append(dict(profile=list(profile),rank_before=current,rank_after=nr));work.append(r);current=nr
  if current==full_rank:break
 return dict(columns=cols,profiles=profiles,occupied_profiles=len(rows),rank=rank,nullity=len(basis),additional_aliases=len(basis)-2,canonical_nullspace=[[[x.numerator,x.denominator]for x in b]for b in basis],contrasts=contrasts,full_design_rank=full_rank,minimum_additional_profile_rows=full_rank-rank,lexicographic_completion=aug)
