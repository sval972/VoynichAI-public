"""Integer forward elimination, gcd normalization and triangular back substitution."""
from fractions import Fraction
from math import gcd,lcm
from itertools import product

def echelon(rows,width):
 a=[]
 for raw in rows:
  if len(raw)!=width:raise ValueError('width')
  values=[Fraction(x)for x in raw];den=lcm(*(x.denominator for x in values));a.append([int(x*den)for x in values])
 piv=[];r=0
 for c in range(width):
  found=None
  for j in range(r,len(a)):
   if a[j][c]!=0:found=j;break
  if found is None:continue
  a[r],a[found]=a[found],a[r]
  for j in range(r+1,len(a)):
   if a[j][c]==0:continue
   z=a[j][c];v=a[r][c];new=[v*x-z*y for x,y in zip(a[j],a[r])];d=gcd(*new)
   a[j]=[x//d for x in new]if d else new
  d=gcd(*a[r]);a[r]=[x//d for x in a[r]]
  if a[r][c]<0:a[r]=[-x for x in a[r]]
  piv.append(c);r+=1
 return a[:r],piv

def nullspace(rows,n):
 a,p=echelon(rows,n);basis=[]
 for j in range(n):
  if j in p:continue
  v=[Fraction(0)for _ in range(n)];v[j]=Fraction(1)
  for i in range(len(p)-1,-1,-1):
   c=p[i];v[c]=-sum(Fraction(a[i][k])*v[k]for k in range(c+1,n))/a[i][c]
  basis.append(v)
 return basis

def calculate(profiles,levels):
 fields=('H','L','I');columns=[];index={};offset=0
 for f in fields:
  for value in levels[f]:columns.append(f+':'+value);index[(f,value)]=offset;offset+=1
 def encode(p):
  v=[0]*offset
  for k,f in enumerate(fields):v[index[(f,p[k])]]=1
  return v
 rows=[]
 for p in profiles:
  if len(p['groups'])!=0:rows.append(encode(p['profile']))
 rank=len(echelon(rows,offset)[1]);basis=nullspace(rows,offset);contrasts=[]
 for f in fields:
  for i in range(len(levels[f])):
   for j in range(i+1,len(levels[f])):
    left=levels[f][i];right=levels[f][j];v=[0]*offset;v[index[(f,left)]]=1;v[index[(f,right)]]=-1;contrasts.append(dict(field=f,left=left,right=right,estimable=len(echelon(rows+[v],offset)[1])==rank))
 full_profiles=list(product(*(levels[f]for f in fields)));full_rank=len(echelon([encode(p)for p in full_profiles],offset)[1]);working=rows[:];current=rank;completion=[]
 for p in full_profiles:
  candidate=encode(p);newrank=len(echelon(working+[candidate],offset)[1])
  if newrank!=current:completion.append(dict(profile=list(p),rank_before=current,rank_after=newrank));working.append(candidate);current=newrank
  if current==full_rank:break
 return dict(columns=columns,profiles=profiles,occupied_profiles=len(rows),rank=rank,nullity=len(basis),additional_aliases=len(basis)-2,canonical_nullspace=[[[x.numerator,x.denominator]for x in b]for b in basis],contrasts=contrasts,full_design_rank=full_rank,minimum_additional_profile_rows=full_rank-rank,lexicographic_completion=completion)
