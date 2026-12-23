"""Uniform open Euler trails conditional on exact order2 line event counts."""
from collections import Counter,deque
from math import factorial,prod,log
S='<START>';END='<EOS>'

def determinant(matrix):
    a=[list(r) for r in matrix];n=len(a);old=1;sign=1
    for k in range(n-1):
        p=next((i for i in range(k,n) if a[i][k]),None)
        if p is None:return 0
        if p!=k:a[k],a[p]=a[p],a[k];sign=-sign
        pivot=a[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                x=a[i][j]*pivot-a[i][k]*a[k][j];assert x%old==0;a[i][j]=x//old
            a[i][k]=0
        old=pivot
    return sign*a[-1][-1] if n else 1

def event_counts(line):
    state=(S,line[0]);c=Counter()
    for u in list(line[1:])+[END]:c[state,u]+=1;state=(state[-1],u)
    return c

class LocalTypeclass:
    def __init__(self,line):
        if not isinstance(line,str) or not line or line.startswith(' ') or line.endswith(' ') or '  ' in line:raise ValueError('Nonempty space-delimited glyph line')
        if len(line)>4096:raise ValueError('4096event cap')
        self.line=line;self.vertices=[];self.ids={};self.edges=[];self.out=[]
        def vertex(v):
            if v not in self.ids:self.ids[v]=len(self.vertices);self.vertices.append(v);self.out.append([])
            return self.ids[v]
        self.start=vertex((S,line[0]));state=self.start
        for u in list(line[1:])+[END]:
            target=vertex((self.vertices[state][-1],u));e=len(self.edges);self.edges.append((state,target,u));self.out[state].append(e);state=target
        self.root=state;assert not self.out[state];vs=[i for i in range(len(self.vertices)) if i!=self.root];where={v:i for i,v in enumerate(vs)};a=[[0]*len(vs) for _ in vs]
        for u,v,_ in self.edges:
            if u!=v:
                a[where[u]][where[u]]+=1
                if v!=self.root:a[where[u]][where[v]]-=1
        self.trees=determinant(a);assert self.trees>=1
        self.parallel=Counter((u,v) for u,v,_ in self.edges)
        self.lifts=prod(factorial(c) for c in self.parallel.values());self.arrangements=prod(factorial(len(self.out[v])-1) for v in vs);self.labelled=self.trees*self.arrangements
        assert self.labelled%self.lifts==0;self.size=self.labelled//self.lifts;assert self.size>=1
        self.log_probability=-log(self.size);self.original_events=event_counts(line)

    def spell(self,orders):
        cursor=[0]*len(self.out);state=self.start;ids=[];letters=[self.line[0]]
        for _ in range(len(self.edges)):
            e=orders[state][cursor[state]];cursor[state]+=1;u,state,emission=self.edges[e];ids.append(e);letters.append(emission)
        assert state==self.root and letters[-1]==END and sorted(ids)==list(range(len(self.edges)))
        line=''.join(letters[:-1]);assert event_counts(line)==self.original_events
        return line,ids

    def deterministic(self,latest=False,reverse=False):
        incoming=[[] for _ in self.out]
        for u,v,_ in self.edges:incoming[v].append(u)
        distances={self.root:0};q=deque([self.root])
        while q:
            v=q.popleft()
            for u in incoming[v]:
                if u not in distances:distances[u]=distances[v]+1;q.append(u)
        assert len(distances)==len(self.out);tree=[None]*len(self.out);orders=[]
        for v,es in enumerate(self.out):
            if v==self.root:orders.append([]);continue
            eligible=[e for e in es if distances[self.edges[e][1]]==distances[v]-1];tree[v]=eligible[-1] if latest else eligible[0];rest=[e for e in es if e!=tree[v]]
            orders.append((list(reversed(rest)) if reverse else rest)+[tree[v]])
        return self.spell(orders)[0]

    def mobility(self):
        lines=[self.deterministic(a,b) for a in (False,True) for b in (False,True)]
        bags={tuple(sorted(Counter(s.split(' ')).items())) for s in [self.line]+lines}
        return dict(typeclass_size=self.size,bag_mobile=len(bags)>1,witnesses=lines,distinct_witness_bags=len(bags))

    def sample(self,rng):
        inside=[False]*len(self.out);inside[self.root]=True;tree=[None]*len(self.out);steps=0
        for origin in range(len(self.out)):
            u=origin
            while not inside[u]:
                steps+=1
                if steps>100000:raise RuntimeError('100000Wilsonstepcap; original partial required')
                e=self.out[u][rng.randrange(len(self.out[u]))];tree[u]=e;u=self.edges[e][1]
            u=origin
            while not inside[u]:inside[u]=True;u=self.edges[tree[u]][1]
        orders=[]
        for v,es in enumerate(self.out):
            if v==self.root:orders.append([]);continue
            rest=[e for e in es if e!=tree[v]]
            for i in reversed(range(1,len(rest))):j=rng.randrange(i+1);rest[i],rest[j]=rest[j],rest[i]
            orders.append(rest+[tree[v]])
        line,edges=self.spell(orders)
        return dict(line=line,edge_ids=edges,tree_edge_ids=tree,Wilson_steps=steps,typeclass_size=self.size,conditional_log_probability=self.log_probability)
