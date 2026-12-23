"""Row Levenshtein, rebuilt chunks and dictionary outside anchors."""
from tools.E988_universal_A import certify
def distance(a,b,cap=1000000):
 if type(cap)is not int or cap<0:raise ValueError('cell cap')
 if (len(a)+1)*(len(b)+1)>cap:return None
 previous=list(range(len(b)+1))
 for i,left in enumerate(a,1):
  current=[i]
  for j,right in enumerate(b,1):current.append(min(previous[j]+1,current[j-1]+1,previous[j-1]+int(left!=right)))
  previous=current
 return previous[-1]
def analyse(a,b,chunks,spans,cap=1000000,universal_D_cap=4096):
 if type(a)is not str or type(b)is not str or type(chunks)is not list or type(spans)is not list or len(chunks)!=len(spans)+1 or any(type(v)is not str for v in chunks):raise ValueError('annotation shape')
 if any(type(p)is not list or len(p)!=2 or any(type(x)is not str or not x for x in p)for p in spans):raise ValueError('marker pairs')
 made_a=[];made_b=[];outside={};i=j=0;span_cost=0;span_complete=True
 for k,chunk in enumerate(chunks):
  made_a.append(chunk);made_b.append(chunk)
  for shift in range(len(chunk)):outside[i+shift]=j+shift
  i+=len(chunk);j+=len(chunk)
  if k<len(spans):
   x,y=spans[k];made_a.append(x);made_b.append(y);i+=len(x);j+=len(y);cost=distance(x,y,cap)
   if cost is None:span_complete=False
   else:span_cost+=cost
 if ''.join(made_a)!=a or ''.join(made_b)!=b:raise ValueError('source reconstruction')
 if not span_complete:span_cost=None
 D=distance(a,b,cap);complete=D is not None and span_cost is not None;compatible=None if not complete else D==span_cost
 if complete:assert D<=span_cost,'source-respecting path must be feasible'
 result=dict(global_cost=D,span_cost=span_cost,cost_complete=complete,compatible=compatible,cost_gap=None if not complete else span_cost-D,outside_pairs=[[k,v]for k,v in sorted(outside.items())],outside_count=len(outside))
 if D is None:status='CENSORED_GLOBAL_COST';u=None
 elif D>universal_D_cap:status='CENSORED_UNIVERSAL_D_CAP';u=None
 else:
  u,_=certify(a,b,D,cap);status=u['status']
  if status!='COMPLETE':u=None
 if u is None:return dict(**result,universal_status=status,universal_pairs=None,universal_path_count_cap2=None,universal_outside_agree=None,universal_outside_contradict=None,universal_unscored_inside=None,outside_abstentions=None,contradictions=None)
 pairs=u['universal_pairs'];agree=0;wrong=[];inside=0;seen=set()
 for x,y in pairs:
  assert x not in seen;seen.add(x)
  if x not in outside:inside+=1
  elif outside[x]==y:agree+=1
  else:wrong.append([x,y,outside[x]])
 if compatible is True:assert not wrong,'compatible annotation cannot contradict universal outside match'
 return dict(**result,universal_status='COMPLETE',universal_pairs=pairs,universal_path_count_cap2=u['optimal_path_count_cap2'],universal_outside_agree=agree,universal_outside_contradict=len(wrong),universal_unscored_inside=inside,outside_abstentions=len(outside)-agree-len(wrong),contradictions=wrong)
