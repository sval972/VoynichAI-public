"""Anti-diagonal exact counts and independent forbidden-vertex cost tests."""
def solve(x,y,blocked=None,count_bits=4096,want_count=True):
 n=len(x);m=len(y);inf=n+m+1;ceiling=(1<<count_bits)+1;one_d=two_d=[inf]*(n+1);one_n=two_n=[0]*(n+1)
 for rank in range(n+m+1):
  d=[inf]*(n+1);counts=[0]*(n+1)
  for i in range(max(0,rank-m),min(n,rank)+1):
   j=rank-i
   if blocked==(i,j):continue
   if i==0 and j==0:d[i]=0;counts[i]=1;continue
   alternatives=[]
   if i:alternatives.append((one_d[i-1]+1,one_n[i-1]))
   if j:alternatives.append((one_d[i]+1,one_n[i]))
   if i and j:alternatives.append((two_d[i-1]+(x[i-1]!=y[j-1]),two_n[i-1]))
   value=min(v for v,_ in alternatives)
   if value>=inf:continue
   d[i]=value
   if want_count:counts[i]=min(ceiling,sum(c for v,c in alternatives if v==value))
  two_d,one_d=one_d,d;two_n,one_n=one_n,counts
 return(None,0)if one_d[n]>=inf else(one_d[n],one_n[n])

def certify(a,b,queries,cap=1000000,count_bits=4096):
 if type(a)!=str or type(b)!=str or type(queries)!=list or type(cap)!=int or cap<0 or type(count_bits)!=int or count_bits<1 or count_bits>4096:raise ValueError('arguments')
 for q in queries:
  if type(q)!=list or len(q)!=2 or type(q[0])!=int or type(q[1])!=int or q[0]<0 or q[0]>len(a)or q[1]<0 or q[1]>len(b):raise ValueError('query')
 if (len(a)+1)*(len(b)+1)>cap:return {'status':'CENSORED_CELL_CAP','distance':None,'total_paths':None,'count_censored':None,'mandatory':[None for _ in queries]}
 distance,count=solve(a,b,count_bits=count_bits);assert distance is not None and count>0
 censored=count>1<<count_bits;by_vertex={}
 if not censored:
  for q in queries:
   key=tuple(q)
   if key in by_vertex:continue
   without,_=solve(a,b,blocked=key,count_bits=count_bits,want_count=False);assert without is None or without>=distance
   by_vertex[key]=without is None or without>distance
 return dict(status='CENSORED_PATH_COUNT'if censored else'COMPLETE',distance=distance,total_paths=None if censored else str(count),count_censored=censored,mandatory=[None if censored else by_vertex[tuple(q)]for q in queries])
