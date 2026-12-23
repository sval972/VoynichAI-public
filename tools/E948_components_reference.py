"""Separate DSU and completion enumeration; imports no producer kernel."""
def validate(v):
 if type(v)is not dict or sorted(v)!=sorted(['width','height','connectivity','scope','expected_intervals','expected_completion_visits']):raise ValueError('fields')
 if any(type(v[k])is not int or v[k]<1 or v[k]>3 for k in ['width','height']):raise ValueError('size')
 if type(v['connectivity'])is not int or v['connectivity']!=4 or v['scope']!='ALL_INTERVALS':raise ValueError('four-neighbor only')
 if any(type(v[k])is not int or v[k]<0 or v[k]>1000000000 for k in ['expected_intervals','expected_completion_visits']):raise ValueError('expected counts')
 return v['width'],v['height']

def parts(mask,w,h,connectivity=4):
 if type(w)is not int or type(h)is not int or not 1<=w<=3 or not 1<=h<=3 or type(mask)is not int or mask<0 or mask>=2**(w*h)or connectivity not in [4,8]:raise ValueError('mask/grid')
 vertices=[i for i in range(w*h)if mask&(2**i)];parent={i:i for i in vertices}
 def root(x):
  while parent[x]!=x:x=parent[x]
  return x
 for a in vertices:
  for b in vertices:
   dy=abs(a//w-b//w);dx=abs(a%w-b%w)
   adjacent=(dx+dy==1)if connectivity==4 else(max(dx,dy)==1)
   if a<b and adjacent:parent[root(b)]=root(a)
 groups={}
 for i in vertices:groups.setdefault(root(i),[]).append(i)
 return sorted([sum(2**i for i in g)for g in groups.values()],key=lambda x:(x&-x))

def interval(L,U,w,h,counts=None):
 if type(L)is not int or type(U)is not int or L<0 or U<0 or L>=2**(w*h)or U>=2**(w*h)or L&U!=L:raise ValueError('L/U')
 if counts is None:counts=[len(parts(k,w,h))for k in range(2**(w*h))]
 free=U^L;sub=free;minimum=10;maximum=-1;minmask=maxmask=None;visits=0
 while True:
  K=L|sub;c=counts[K];visits+=1
  if c<minimum or c==minimum and K<minmask:minimum=c;minmask=K
  if c>maximum or c==maximum and K<maxmask:maximum=c;maxmask=K
  if sub==0:break
  sub=(sub-1)&free
 return dict(L=L,U=U,minimum=minimum,maximum=maximum,minimum_mask=minmask,maximum_mask=maxmask,completion_visits=visits)

def solve(v):
 w,h=validate(v);n=w*h;counts=[len(parts(k,w,h))for k in range(2**n)];rows=[]
 for U in range(2**n):
  for L in range(2**n):
   if L&U==L:rows.append(interval(L,U,w,h,counts))
 diagonal=None
 if(w,h)==(3,3):
  free=11;sub=free;maximum8=0
  while True:
   maximum8=max(maximum8,len(parts(sub,w,h,8)))
   if sub==0:break
   sub=(sub-1)&free
  diagonal=dict(L=0,U=11,K=10,four_count=len(parts(10,w,h,4)),eight_count=len(parts(10,w,h,8)),maximum8=maximum8)
 return dict(width=w,height=h,connectivity=4,enumeration='ASCENDING_U_THEN_L',mask_component_counts=counts,rows=rows,completion_visits=sum(row['completion_visits']for row in rows),diagonal_counterexample=diagonal)
