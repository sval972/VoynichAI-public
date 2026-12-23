"""Anti-diagonal distances, literal segment walk and array outside anchors."""
from tools.E988_universal_B import certify
def distance(x,y,cap=1000000):
 if type(cap)!=int or cap<0:raise ValueError('cap type')
 if (len(x)+1)*(len(y)+1)>cap:return None
 if len(x)>len(y):x,y=y,x
 n=len(x);m=len(y)
 if n==0:return m
 infinity=n+m+1;two=[infinity]*(n+1);one=[infinity]*(n+1)
 for rank in range(n+m+1):
  now=[infinity]*(n+1)
  for i in range(max(0,rank-m),min(n,rank)+1):
   j=rank-i
   if not i:now[i]=j
   elif not j:now[i]=i
   else:now[i]=min(one[i-1]+1,one[i]+1,two[i-1]+(x[i-1]!=y[j-1]))
  two,one=one,now
 return one[n]
def analyse(a,b,chunks,spans,cap=1000000,universal_D_cap=4096):
 if type(a)!=str or type(b)!=str or type(chunks)!=list or type(spans)!=list or len(chunks)!=len(spans)+1 or any(type(v)!=str for v in chunks):raise ValueError('frame')
 for p in spans:
  if type(p)!=list or len(p)!=2 or any(type(v)!=str or len(v)==0 for v in p):raise ValueError('spans')
 mapping=[None]*len(a);i=j=0;total=0;spans_done=True
 for part in range(len(chunks)):
  text=chunks[part];end_i=i+len(text);end_j=j+len(text)
  if a[i:end_i]!=text or b[j:end_j]!=text:raise ValueError('outside reconstruction')
  for position in range(i,end_i):mapping[position]=j+position-i
  i=end_i;j=end_j
  if part<len(spans):
   am,ex=spans[part];next_i=i+len(am);next_j=j+len(ex)
   if a[i:next_i]!=am or b[j:next_j]!=ex:raise ValueError('marker reconstruction')
   i=next_i;j=next_j;value=distance(am,ex,cap)
   if value is None:spans_done=False
   else:total+=value
 if i!=len(a)or j!=len(b):raise ValueError('unconsumed source scalars')
 D=distance(a,b,cap);span_value=total if spans_done else None;done=D is not None and span_value is not None;compatible=D==span_value if done else None
 if done:assert D<=span_value,'annotation path upper bound'
 anchors=[[position,v]for position,v in enumerate(mapping)if v is not None]
 base=dict(global_cost=D,span_cost=span_value,cost_complete=done,compatible=compatible,cost_gap=span_value-D if done else None,outside_pairs=anchors,outside_count=len(anchors))
 if D is None:state='CENSORED_GLOBAL_COST';certificate=None
 elif D>universal_D_cap:state='CENSORED_UNIVERSAL_D_CAP';certificate=None
 else:
  certificate,_=certify(a,b,D,cap);state=certificate['status']
  if state!='COMPLETE':certificate=None
 if certificate is None:return dict(**base,universal_status=state,universal_pairs=None,universal_path_count_cap2=None,universal_outside_agree=None,universal_outside_contradict=None,universal_unscored_inside=None,outside_abstentions=None,contradictions=None)
 correct=unknown=0;conflicts=[];used=set()
 for left,right in certificate['universal_pairs']:
  assert left not in used;used.add(left);expected=mapping[left]
  if expected is None:unknown+=1
  elif expected!=right:conflicts.append([left,right,expected])
  else:correct+=1
 if compatible is True:assert len(conflicts)==0,'universal contradicts feasible source-frame optimum'
 return dict(**base,universal_status='COMPLETE',universal_pairs=certificate['universal_pairs'],universal_path_count_cap2=certificate['optimal_path_count_cap2'],universal_outside_agree=correct,universal_outside_contradict=len(conflicts),universal_unscored_inside=unknown,outside_abstentions=len(anchors)-correct-len(conflicts),contradictions=conflicts)
