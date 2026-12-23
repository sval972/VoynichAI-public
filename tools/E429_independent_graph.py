"""Successor-graph audit derived from E206; never imports production attribution."""
from collections import Counter,defaultdict
def moves(a,b,i,j):
    if i<len(a):yield i+1,j,1,'delete'
    if j<len(b):yield i,j+1,1,'insert'
    if i<len(a) and j<len(b):yield i+1,j+1,int(a[i]!=b[j]),'match' if a[i]==b[j] else 'substitute'
def exhaustive(a,b):
    paths=[]
    def walk(i,j,cost,path):
        if i==len(a) and j==len(b):paths.append((cost,path));return
        for x,y,c,op in moves(a,b,i,j):walk(x,y,cost+c,path+[(i,j,x,y,op)])
    walk(0,0,0,[]);minimum=min(x[0] for x in paths);best=[p for c,p in paths if c==minimum]
    return minimum,len(best),Counter(e for p in best for e in p),len(paths)
def independent_graph(a,b):
    n=len(a);m=len(b);large=n+m+1;d=[[large]*(m+1) for _ in range(n+1)];d[0][0]=0
    for i in range(n+1):
        for j in range(m+1):
            for x,y,c,op in moves(a,b,i,j):d[x][y]=min(d[x][y],d[i][j]+c)
    suffix=[[large]*(m+1) for _ in range(n+1)];suffix[n][m]=0;graph={}
    for i in range(n,-1,-1):
        for j in range(m,-1,-1):
            if i<n or j<m:suffix[i][j]=min(c+suffix[x][y] for x,y,c,op in moves(a,b,i,j))
    for i in range(n+1):
        for j in range(m+1):graph[i,j]=[(x,y,op) for x,y,c,op in moves(a,b,i,j) if d[i][j]+c+suffix[x][y]==d[n][m]]
    f=defaultdict(int);f[0,0]=1
    for i in range(n+1):
        for j in range(m+1):
            for x,y,op in graph[i,j]:f[x,y]+=f[i,j]
    back=defaultdict(int);back[n,m]=1
    for i in range(n,-1,-1):
        for j in range(m,-1,-1):
            if i<n or j<m:back[i,j]=sum(back[x,y] for x,y,op in graph[i,j])
    assert f[n,m]==back[0,0] and d[n][m]==suffix[0][0];edge=Counter()
    for (i,j),out in graph.items():
        for x,y,op in out:
            number=f[i,j]*back[x,y]
            if number:edge[i,j,x,y,op]=number
    return d[n][m],f[n,m],edge
