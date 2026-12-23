"""Full distance matrices and exact prefix/suffix path-count products."""
from array import array

def certify(a,b,queries,cap=1000000,count_bits=4096):
 if type(a)is not str or type(b)is not str or type(queries)is not list or type(cap)is not int or cap<0 or type(count_bits)is not int or not 1<=count_bits<=4096:raise ValueError('vertex contract')
 n,m=len(a),len(b);width=m+1
 for q in queries:
  if type(q)is not list or len(q)!=2 or any(type(v)is not int for v in q)or not 0<=q[0]<=n or not 0<=q[1]<=m:raise ValueError('query coordinates')
 if (n+1)*(m+1)>cap:return dict(status='CENSORED_CELL_CAP',distance=None,total_paths=None,count_censored=None,mandatory=[None]*len(queries))
 limit=1<<count_bits;sentinel=limit+1;F=array('I',[0])*((n+1)*width);G=array('I',[0])*len(F)
 for i in range(n+1):F[i*width]=i
 for j in range(m+1):F[j]=j
 for i in range(1,n+1):
  for j in range(1,m+1):
   k=i*width+j;F[k]=min(F[k-width]+1,F[k-1]+1,F[k-width-1]+(a[i-1]!=b[j-1]))
 for i in range(n+1):G[i*width+m]=n-i
 for j in range(m+1):G[n*width+j]=m-j
 for i in range(n-1,-1,-1):
  for j in range(m-1,-1,-1):
   k=i*width+j;G[k]=min(G[k+width]+1,G[k+1]+1,G[k+width+1]+(a[i]!=b[j]))
 query_set={tuple(q)for q in queries};prefix={};suffix={};previous=None
 for i in range(n+1):
  current=[0]*width
  for j in range(m+1):
   k=i*width+j
   if not i and not j:ways=1
   else:
    ways=0
    if i and F[k-width]+1==F[k]:ways+=previous[j]
    if j and F[k-1]+1==F[k]:ways+=current[j-1]
    if i and j and F[k-width-1]+(a[i-1]!=b[j-1])==F[k]:ways+=previous[j-1]
   current[j]=min(sentinel,ways)
   if (i,j)in query_set:prefix[i,j]=current[j]
  previous=current
 total=previous[m];censored=total>limit;following=None
 for i in range(n,-1,-1):
  current=[0]*width
  for j in range(m,-1,-1):
   k=i*width+j
   if i==n and j==m:ways=1
   else:
    ways=0
    if i<n and G[k+width]+1==G[k]:ways+=following[j]
    if j<m and G[k+1]+1==G[k]:ways+=current[j+1]
    if i<n and j<m and G[k+width+1]+(a[i]!=b[j])==G[k]:ways+=following[j+1]
   current[j]=min(sentinel,ways)
   if (i,j)in query_set:suffix[i,j]=current[j]
  following=current
 assert following[0]==total
 distance=F[-1];mandatory=[]
 for i,j in queries:
  mandatory.append(None if censored else bool(F[i*width+j]+G[i*width+j]==distance and prefix[i,j]*suffix[i,j]==total))
 return dict(status='CENSORED_PATH_COUNT'if censored else'COMPLETE',distance=distance,total_paths=None if censored else str(total),count_censored=censored,mandatory=mandatory)
