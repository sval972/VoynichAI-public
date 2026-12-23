"""Small full matrix and explicit paths, independent of rank-cut certificates."""
def oracle(a,b):
 n,m=len(a),len(b);d=[[0]*(m+1)for _ in range(n+1)]
 for i in range(n+1):d[i][0]=i
 for j in range(m+1):d[0][j]=j
 for i in range(1,n+1):
  for j in range(1,m+1):d[i][j]=min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+(a[i-1]!=b[j-1]))
 def paths(i,j):
  if not i and not j:yield frozenset();return
  if i and d[i-1][j]+1==d[i][j]:
   for p in paths(i-1,j):yield p|{(i-1,j,0)}
  if j and d[i][j-1]+1==d[i][j]:
   for p in paths(i,j-1):yield p|{(i,j-1,1)}
  if i and j and d[i-1][j-1]+(a[i-1]!=b[j-1])==d[i][j]:
   for p in paths(i-1,j-1):yield p|{(i-1,j-1,2)}
 values=list(paths(n,m));intersection=set(values[0])
 for value in values:intersection.intersection_update(value)
 return d[n][m],sorted([i,j]for i,j,k in intersection if k==2 and a[i]==b[j]),min(2,len(values))

def constrained(a,b,chunks,spans):
 """Enumerate every edit path, requiring exact outside edges AND span vertices."""
 required_vertices={(0,0)};required_edges=set();i=j=0
 for k,chunk in enumerate(chunks):
  for _ in chunk:required_edges.add((i,j,i+1,j+1));i+=1;j+=1
  required_vertices.add((i,j))
  if k<len(spans):i+=len(spans[k][0]);j+=len(spans[k][1]);required_vertices.add((i,j))
 assert (i,j)==(len(a),len(b));best=None
 def walk(i,j,cost,vertices,edges):
  nonlocal best
  if best is not None and cost>=best:return
  if i==len(a)and j==len(b):
   if required_vertices<=vertices and required_edges<=edges:best=cost
   return
  steps=[]
  if i<len(a):steps.append((i+1,j,1))
  if j<len(b):steps.append((i,j+1,1))
  if i<len(a)and j<len(b):steps.append((i+1,j+1,int(a[i]!=b[j])))
  for x,y,c in steps:walk(x,y,cost+c,vertices|{(x,y)},edges|{(i,j,x,y)})
 walk(0,0,0,{(0,0)},set());return best
