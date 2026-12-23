"""B: directed cut costs, union-find, separate mask decode and exact maxflow."""
from tools.E912_connector_reference import measure
def validate(m):
 if type(m)!=dict or sorted(m)!=['costs','height','weights','width']:raise ValueError('schema')
 width=m['width'];height=m['height']
 if type(width)!=int or width<1 or width>3 or type(height)!=int or height<1 or height>3:raise ValueError('size')
 if type(m['costs'])!=list or len(m['costs'])!=width*height:raise ValueError('cost count')
 for pair in m['costs']:
  if type(pair)!=list or len(pair)!=2:raise ValueError('pair')
  for cost in pair:
   if type(cost)!=int or cost<0 or cost>100:raise ValueError('cost')
 if type(m['weights'])!=list or len(m['weights'])==0:raise ValueError('weights')
 previous=-1
 for value in m['weights']:
  if type(value)!=int or value<0 or value>2 or value<=previous:raise ValueError('weight order')
  previous=value
 return width,height
def network(m,c):
 w,h=validate(m);n=w*h;s=n;t=n+1;capacity=[[0]*(n+2)for _ in range(n+2)]
 for i,pair in enumerate(m['costs']):capacity[s][i]=pair[0];capacity[i][t]=pair[1]
 for i in range(n):
  for j in range(i):
   if abs(i%w-j%w)+abs(i//w-j//w)==1:capacity[i][j]=capacity[j][i]=c
 return capacity,s,t
def maxflow(capacity,s,t):
 n=len(capacity)
 if type(capacity)!=list or n<2 or type(s)!=int or type(t)!=int or s==t or not 0<=s<n or not 0<=t<n:raise ValueError('network')
 if any(type(row)!=list or len(row)!=n or any(type(x)!=int or x<0 for x in row)for row in capacity):raise ValueError('capacity')
 residual=[row[:]for row in capacity];flow=0
 while True:
  parent={s:None};queue=[s]
  for i in queue:
   for j in range(n):
    if residual[i][j]>0 and j not in parent:parent[j]=i;queue.append(j)
  if t not in parent:break
  path=[];v=t
  while v!=s:u=parent[v];path.append((u,v));v=u
  push=min(residual[u][v]for u,v in path)
  for u,v in path:residual[u][v]-=push;residual[v][u]+=push
  flow+=push
 return dict(value=flow,source=s,sink=t,capacity=capacity,residual=residual,reachable=sorted(parent))
def solve(m):
 w,h=validate(m);n=w*h;conditions=[];certificates=[]
 for c in m['weights']:
  cap,s,t=network(m,c);rows=[]
  pairs=[(j,i)for i in range(n)for j in range(i)if abs(i%w-j%w)+abs(i//w-j//w)==1]
  for code in range(2**n):
   left=code;labels=[]
   for _ in range(n):left,bit=divmod(left,2);labels.append(bit)
   side={s}|{i for i,x in enumerate(labels)if x==1}
   unary=sum(cap[u][v]for u in range(n+2)for v in range(n+2)if u in side and v not in side and (u==s or v==t))
   total=sum(cap[u][v]for u in range(n+2)for v in range(n+2)if u in side and v not in side)
   boundary=sum(labels[i]!=labels[j]for i,j in pairs)
   parent={i:i for i in range(n)if labels[i]==1}
   def root(i):
    while parent[i]!=i:i=parent[i]
    return i
   for i,j in pairs:
    if i in parent and j in parent:parent[root(i)]=root(j)
   groups={}
   for i in parent:groups.setdefault(root(i),[]).append(i)
   partitions=sorted(sorted(v)for v in groups.values());picture=[[labels[y*w+x]for x in range(w)]for y in range(h)]
   score,graph=measure(picture,2,4);assert total==unary+c*boundary
   rows.append([code,unary,boundary,total,partitions,score,graph])
  least=min(x[3]for x in rows);indices=[i for i,x in enumerate(rows)if x[3]==least]
  conditions.append(dict(weight=c,rows=rows,minimum=dict(weight=c,energy=least,masks=indices,scores=[rows[i][5]for i in indices],component_counts=[len(rows[i][4])for i in indices])))
  cert=maxflow(cap,s,t);assert cert['value']==least;certificates.append(cert)
 return dict(width=w,height=h,conditions=conditions),certificates
