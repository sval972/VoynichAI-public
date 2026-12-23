import itertools
from tools.E992_vertices_A import certify as A
from tools.E992_vertices_B import certify as B,solve
from tools.E992_calibration_A import analyse as CA
from tools.E992_calibration_B import analyse as CB
def oracle(a,b):
 n,m=len(a),len(b);d=[[0]*(m+1)for _ in range(n+1)]
 for i in range(n+1):d[i][0]=i
 for j in range(m+1):d[0][j]=j
 for i in range(1,n+1):
  for j in range(1,m+1):d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+int(a[i-1]!=b[j-1]))
 def paths(i,j):
  if i==0 and j==0:yield {(0,0)};return
  options=[]
  if i and d[i-1][j]+1==d[i][j]:options.append((i-1,j))
  if j and d[i][j-1]+1==d[i][j]:options.append((i,j-1))
  if i and j and d[i-1][j-1]+(a[i-1]!=b[j-1])==d[i][j]:options.append((i-1,j-1))
  for x,y in options:
   for p in paths(x,y):yield p|{(i,j)}
 values=list(paths(n,m));intersection=set(values[0])
 for p in values:intersection&=p
 return d[n][m],len(values),intersection

def brute_avoid(a,b,blocked):
 best=None
 def visit(i,j,cost):
  nonlocal best
  if (i,j)==blocked or best is not None and cost>=best:return
  if (i,j)==(len(a),len(b)):best=cost;return
  if i<len(a):visit(i+1,j,cost+1)
  if j<len(b):visit(i,j+1,cost+1)
  if i<len(a)and j<len(b):visit(i+1,j+1,cost+int(a[i]!=b[j]))
 visit(0,0,0);return best

def qualify():
 strings=[''.join(v)for n in range(5)for v in itertools.product('ab',repeat=n)];cases=queries_checked=0
 for a in strings:
  for b in strings:
   queries=[[i,j]for i in range(len(a)+1)for j in range(len(b)+1)];queries+=[[0,0],[len(a),len(b)]];distance,count,mandatory=oracle(a,b);x=A(a,b,queries);assert x==B(a,b,queries)
   assert x['status']=='COMPLETE'and x['distance']==distance and x['total_paths']==str(count)and x['mandatory']==[tuple(q)in mandatory for q in queries]
   cases+=1;queries_checked+=len(queries)
 hands=[('',''),('a',''),('','ab'),('ab','ba'),('aa','aaa'),('é\0\r\n','e\u0301\0\r\n'),('\ue000','a')];avoidance=0
 for a,b in hands:
  points=[[i,j]for i in range(len(a)+1)for j in range(len(b)+1)];x=A(a,b,points);assert x==B(a,b,points)
  d,c,m=oracle(a,b);assert x['distance']==d and x['total_paths']==str(c)and x['mandatory']==[tuple(q)in m for q in points]
  if len(a)+len(b)<=5:
   for q in points:assert solve(a,b,tuple(q),want_count=False)[0]==brute_avoid(a,b,tuple(q));avoidance+=1
 for fn in [A,B]:
  assert fn('aa','aaaa',[[0,0],[2,4]],count_bits=1)['mandatory']==[None,None]
  assert fn('aa','aaaa',[],count_bits=1)['status']=='CENSORED_PATH_COUNT'
  assert fn('a','aa',[[0,0],[1,2]],count_bits=1)['total_paths']=='2'
  assert fn('a','b',[[0,0]],cap=0)['status']=='CENSORED_CELL_CAP'
  for queries in [[[True,0]],[[-1,0]],[[2,0]],[[0]],[[0,0,0]],[(0,0)],['bad']]:
   try:fn('a','b',queries)
   except(ValueError,TypeError):pass
   else:raise AssertionError('bad query')
  for bits in [0,True,4097]:
   try:fn('a','b',[],count_bits=bits)
   except ValueError:pass
   else:raise AssertionError('bad bits')
 x=CA('aa','aaa',['a',''],[['a','aa']]);assert x==CB('aa','aaa',['a',''],[['a','aa']])and x['compatible']is True and x['boundary_necessity']['all_spans_forced']is False
 x=CA('aa','aaa',['','',''],[['a','a'],['a','aa']]);assert x==CB('aa','aaa',['','',''],[['a','a'],['a','aa']])and x['boundary_necessity']['distinct_queried_vertices']==3 and x['boundary_necessity']['span_total']==2
 x=CA('aa','aaaa',['',''],[['aa','aaaa']],count_bits=1);assert x==CB('aa','aaaa',['',''],[['aa','aaaa']],count_bits=1)and x['boundary_necessity']['all_spans_forced']is None
 return dict(status='PASS',exhaustive_owned_pairs=cases,all_grid_and_duplicate_queries=queries_checked,full_optimal_path_vertex_intersection_oracle=True,explicit_all_path_avoidance_minima=avoidance,hand_cases=len(hands),exact_counts_censor_boundary_2power_limit_and_cell_caps=True,compatible_but_optional_endpoint=True,adjacent_empty_chunks_duplicate_boundary_events_retained=True,no_actual_source=True)
