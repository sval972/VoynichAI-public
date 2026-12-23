"""Four-neighbor component extrema using explicit matching/cover certificates."""
def spec(v):
 if type(v)!=dict or set(v)!=set(['width','height','connectivity','scope','expected_intervals','expected_completion_visits']):raise ValueError('spec fields')
 for k in ['width','height']:
  if type(v[k])!=int or not 1<=v[k]<=3:raise ValueError('dimensions')
 if type(v['connectivity'])!=int or v['connectivity']!=4 or v['scope']!='ALL_INTERVALS':raise ValueError('scope/adjacency')
 for k in ['expected_intervals','expected_completion_visits']:
  if type(v[k])!=int or not 0<=v[k]<=10**9:raise ValueError('prediction type')
 return v['width'],v['height']

def neighbors(w,h):
 return {i:sorted(j for j in range(w*h)if abs(i//w-j//w)+abs(i%w-j%w)==1)for i in range(w*h)}

def components(mask,w,h):
 if type(w)!=int or type(h)!=int or not 1<=w<=3 or not 1<=h<=3 or type(mask)!=int or not 0<=mask<1<<(w*h):raise ValueError('mask/grid')
 graph=neighbors(w,h);unseen={i for i in graph if mask>>i&1};out=[]
 while unseen:
  seed=min(unseen);unseen.remove(seed);todo=[seed];bits=0
  while todo:
   p=todo.pop();bits|=1<<p
   for q in graph[p]:
    if q in unseen:unseen.remove(q);todo.append(q)
  out.append(bits)
 return out

def bounds(L,U,w,h):
 if type(L)!=int or type(U)!=int or not 0<=L<=U<1<<(w*h)or L&~U:raise ValueError('interval')
 graph=neighbors(w,h);n=w*h
 mandatory=components(L,w,h);possible=components(U,w,h)
 minparts=[p for p in possible if p&L];minimum_mask=0
 for p in minparts:minimum_mask|=p
 forbidden=L
 for p in range(n):
  if L>>p&1:
   for q in graph[p]:forbidden|=1<<q
 H=U&~forbidden;vertices={p for p in range(n)if H>>p&1}
 left=sorted(p for p in vertices if(p//w+p%w)%2==0)
 right_match={}
 def augment(p,seen):
  for q in graph[p]:
   if q not in vertices or q in seen:continue
   seen.add(q)
   if q not in right_match or augment(right_match[q],seen):right_match[q]=p;return True
  return False
 for p in left:augment(p,set())
 left_match={p:q for q,p in right_match.items()};zl=set(left)-set(left_match);zr=set();todo=sorted(zl)
 while todo:
  p=todo.pop()
  for q in graph[p]:
   if q not in vertices or left_match.get(p)==q or q in zr:continue
   zr.add(q)
   if q in right_match and right_match[q]not in zl:zl.add(right_match[q]);todo.append(right_match[q])
 cover=(set(left)-zl)|zr;independent=vertices-cover;imask=sum(1<<i for i in independent)
 return dict(L=L,U=U,minimum=len(minparts),maximum=len(mandatory)+len(independent),minimum_mask=minimum_mask,maximum_mask=L|imask,H=H,matching=sorted([[p,q]for q,p in right_match.items()]),cover=sorted(cover),independent=sorted(independent))

def solve(v):
 w,h=spec(v);n=w*h;rows=[]
 for code in range(3**n):
  L=U=0;work=code
  for bit in range(n):
   digit=work%3;work//=3
   if digit:U|=1<<bit
   if digit==2:L|=1<<bit
  rows.append(bounds(L,U,w,h))
 return dict(width=w,height=h,connectivity=4,enumeration='BASE3_0_ABSENT_1_OPTIONAL_2_MANDATORY',mask_component_counts=[len(components(k,w,h))for k in range(1<<n)],rows=rows)
