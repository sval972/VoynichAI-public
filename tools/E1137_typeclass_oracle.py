"""Independent CRT class count, explicit loop-erased paths and Euler replay."""
from collections import Counter
from math import prod,factorial,isqrt,log
from tools.E1112_word_oracle import S,END
PRIMES=[]

def prime_at(i):
    while len(PRIMES)<=i:
        x=PRIMES[-1]-2 if PRIMES else 2147483647
        while any(x%d==0 for d in range(3,isqrt(x)+1,2)):x-=2
        PRIMES.append(x)
    return PRIMES[i]

def moddet(matrix,p):
    a=[[x%p for x in r] for r in matrix];value=1
    for j in range(len(a)):
        k=next((k for k in range(j,len(a)) if a[k][j]),None)
        if k is None:return 0
        if j!=k:a[j],a[k]=a[k],a[j];value=-value
        pivot=a[j][j];value=value*pivot%p;inv=pow(pivot,-1,p)
        for k in range(j+1,len(a)):
            t=a[k][j]*inv%p
            if t:
                for l in range(j+1,len(a)):a[k][l]=(a[k][l]-t*a[j][l])%p
    return value%p

def exact_det(matrix,bound):
    x=0;modulus=1;idx=0
    while modulus<=2*bound:
        p=prime_at(idx);idx+=1;x+=modulus*((moddet(matrix,p)-x)*pow(modulus,-1,p)%p);modulus*=p
    assert 0<x<=bound
    return x

class TypeOracle:
    def __init__(self,line):
        self.line=line;assert line and len(line)<=4096 and not line.startswith(' ') and not line.endswith(' ') and '  ' not in line
        context=(S,line[0]);self.nodes=[context];self.edges=[];self.adj={context:[]};self.events=Counter()
        for u in [*line[1:],END]:
            target=(context[-1],u)
            if target not in self.adj:self.nodes.append(target);self.adj[target]=[]
            idx=len(self.edges);self.edges.append((context,target,u));self.adj[context].append(idx);self.events[context,u]+=1;context=target
        self.root=context;self.start=self.nodes[0];vs=[v for v in self.nodes if v!=self.root];counts=Counter((u,v) for u,v,_ in self.edges)
        matrix=[[sum(n for (a,b),n in counts.items() if a==u and b!=u) if u==v else -counts[u,v] for v in vs] for u in vs];bound=prod(len(self.adj[v]) for v in vs);self.trees=exact_det(matrix,bound)
        self.lifts=prod(factorial(n) for n in counts.values());self.labelled=self.trees*prod(factorial(len(self.adj[v])-1) for v in vs);assert self.labelled%self.lifts==0;self.size=self.labelled//self.lifts

    def support(self):
        distance={self.root:0}
        while len(distance)<len(self.nodes):
            extra={u:1+min(distance[v] for a,v,_ in self.edges if a==u and v in distance) for u in self.nodes if u not in distance and any(a==u and v in distance for a,v,_ in self.edges)}
            assert extra;distance.update(extra)
        results=[]
        for latest in (False,True):
            for reverse in (False,True):
                queues={}
                for u in self.nodes:
                    if u==self.root:queues[u]=[];continue
                    choices=[e for e in self.adj[u] if distance[self.edges[e][1]]==distance[u]-1];last=choices[-1] if latest else choices[0];rest=[e for e in self.adj[u] if e!=last];queues[u]=(rest[::-1] if reverse else rest)+[last]
                results.append(self.walk(queues)[0])
        bags={tuple(sorted(Counter(s.split(' ')).items())) for s in [self.line]+results}
        return dict(typeclass_size=self.size,bag_mobile=len(bags)>1,witnesses=results,distinct_witness_bags=len(bags))

    def walk(self,queues):
        queues={u:list(q) for u,q in queues.items()};u=self.start;letters=[self.line[0]];ids=[]
        for _ in self.edges:
            e=queues[u].pop(0);assert self.edges[e][0]==u;u=self.edges[e][1];letters.append(self.edges[e][2]);ids.append(e)
        assert u==self.root and letters[-1]==END and len(set(ids))==len(self.edges);line=''.join(letters[:-1]);state=(S,line[0]);events=Counter()
        for z in [*line[1:],END]:events[state,z]+=1;state=(state[-1],z)
        assert events==self.events
        return line,ids

    def sample(self,rng):
        connected={self.root};tree={};steps=0
        for origin in self.nodes:
            if origin in connected:continue
            path=[origin];edges=[];where={origin:0};u=origin
            while u not in connected:
                steps+=1;assert steps<=100000;e=self.adj[u][rng.randrange(len(self.adj[u]))];v=self.edges[e][1]
                if v in where:
                    k=where[v];path=path[:k+1];edges=edges[:k];where={z:i for i,z in enumerate(path)}
                else:edges.append(e);path.append(v);where[v]=len(path)-1
                u=v
            for v,e in zip(path[:-1],edges):tree[v]=e;connected.add(v)
        queues={}
        for v in self.nodes:
            if v==self.root:queues[v]=[];continue
            q=[e for e in self.adj[v] if e!=tree[v]]
            for i in range(len(q)-1,0,-1):j=rng.randrange(i+1);q[j],q[i]=q[i],q[j]
            queues[v]=q+[tree[v]]
        line,ids=self.walk(queues)
        return dict(line=line,edge_ids=ids,tree_edge_ids=[tree.get(v) for v in self.nodes],Wilson_steps=steps,typeclass_size=self.size,conditional_log_probability=-log(self.size))
