"""Full finite current distributions; separate forward/backward algorithms."""
from collections import defaultdict
from math import exp,fsum,isfinite,log,log1p
from tools import E1505_math as old


def add(a,b):
    if a is None:return b
    if b>a:a,b=b,a
    return a+log1p(exp(b-a))


def collect(items):
    out={}
    for k,v in items:out[k]=add(out.get(k),v)
    return dict(sorted(out.items()))


def total(d):return old.logsum(d.values())


def moments(d):
    assert d and all(isfinite(x) for x in d.values())
    assert abs(total(d))<=1e-10
    return fsum(k*exp(v) for k,v in d.items())


class Budget:
    def __init__(self,check=lambda:None,entries=5000000,work=50000000):self.check,self.cap_entries,self.cap_work=check,entries,work;self.entries=self.work=0
    def admit(self,n):
        self.entries+=n;assert self.entries<=self.cap_entries,'POLYNOMIAL_ENTRY_CAP';self.check()
    def multiply(self,n):
        self.work+=n;assert self.work<=self.cap_work,'CONVOLUTION_WORK_CAP';self.check()


def distribution(graph,T,audit,budget):
    # The auditor never uses the backward partition or conditional branch masses.
    if audit:
        polys=[{} for _ in graph.nodes];polys[graph.root]={0:0.};ending=[]
        for i,(position,previous,remaining) in enumerate(graph.nodes):
            d=polys[i];budget.admit(len(d));assert len(d)<=2*graph.n+1
            if position==graph.n-1:
                delta=old.edge(previous,graph.last)+graph.chord
                ending.extend((c+delta,p+log(T[previous][graph.last])) for c,p in d.items())
            else:
                for s,num,den,child in graph.children[i]:
                    delta=old.edge(previous,s);factor=log(num)-log(den)+log(T[previous][s]);target=polys[child]
                    for c,p in d.items():target[c+delta]=add(target.get(c+delta),p+factor)
            polys[i]=None
        result=collect(ending);mass=total(result);out={c:p-mass for c,p in result.items()}
    else:
        partition=old.Partition(graph,T,False,budget.check);polys=[None for _ in graph.nodes]
        for i in range(graph.states-1,-1,-1):
            position,previous,remaining=graph.nodes[i]
            if position==graph.n-1:out={old.edge(previous,graph.last):0.}
            else:
                items=[]
                for s,num,den,child in graph.children[i]:
                    factor=log(num)-log(den)+log(T[previous][s])+log(partition.z[child])-log(partition.z[i]);delta=old.edge(previous,s)
                    items.extend((c+delta,p+factor) for c,p in polys[child].items())
                out=collect(items)
            assert len(out)<=2*graph.n+1;budget.admit(len(out));polys[i]=out
        out={c+graph.chord:p for c,p in polys[graph.root].items()};mass=partition.log_mass
    assert abs(total(out))<=1e-10
    return out,mass


def mix(distributions,logweights):
    norm=old.logsum(logweights)
    return collect((c,p+w-norm) for d,w in zip(distributions,logweights,strict=True) for c,p in d.items())


def convolve(a,b,budget):
    budget.multiply(len(a)*len(b));out=collect((x+y,p+q) for x,p in a.items() for y,q in b.items())
    assert abs(total(out))<=1e-10
    return out


def interval(d):
    assert abs(total(d))<=1e-10
    cumulative=0.;low=high=None
    for c,p in sorted(d.items()):
        cumulative+=exp(p)
        if low is None and cumulative>=.025:low=c
        if high is None and cumulative>=.975:high=c
    assert low is not None and high is not None
    return [low,high]


def selfcheck():
    rows=[dict(states=[1,2],lengths=[2,2]),dict(states=[0,1,2],lengths=[2]*3),
          dict(states=[0,1,2,3,0,1],lengths=[2,2,3,2,3,2]),dict(states=[0,0,2,0,3],lengths=[2]*5)]
    matrices=[old.matrices([[1.7,.6],[.5,1.4]]),old.matrices([[1.2,.85],[.8,1.1]])]
    all_distributions=[]
    for row in rows:
        graph=old.Graph(row,list(range(4)),False);assignments=old.tiny_assignments(row);weights=[log(.00001),log(.99999)]
        for law in ('DIRECTED','REVERSIBLE','UNIFORM'):
            outputs=[];logs=[];exact_items=[]
            for j,table in enumerate(matrices):
                T=table[law] if law!='UNIFORM' else [[1.]*4 for _ in range(4)]
                d,z=distribution(graph,T,False,Budget());a,az=distribution(graph,T,True,Budget())
                assert d.keys()==a.keys() and max(abs(d[c]-a[c]) for c in d)<1e-12 and abs(z-az)<1e-12
                outputs.append(d);logs.append(weights[j]+z)
                for placed in assignments:
                    c=old.uniform.parts(placed,list(range(4)),False)[2]
                    value=weights[j]+fsum(log(T[x][y]) for x,y in zip(placed,placed[1:]))-log(len(assignments))
                    exact_items.append((c,value))
            d=mix(outputs,logs);raw=collect(exact_items);norm=total(raw);exact={c:p-norm for c,p in raw.items()}
            assert d.keys()==exact.keys() and max(abs(d[c]-exact[c]) for c in d)<1e-12
            moments(d);all_distributions.append(d)
    a,b=all_distributions[-1],all_distributions[-2];combined=convolve(a,b,Budget())
    assert abs(moments(combined)-moments(a)-moments(b))<1e-12
    tail=mix([{0:0.},{1:0.}],[-1000.,0.]);assert tail[0]==-1000. and tail[1]==0.
    try:Budget(entries=0).admit(1)
    except AssertionError:pass
    else:raise AssertionError('entry cap accepted')
    assert interval({0:log(.5),1:log(.5)})==[0,1]
    return dict(tiny_enumeration=True,duplicates_and_length_classes=True,forward_backward=True,proper_mixture=True,
                complete_support=True,convolution=True,tiny_log_tail_retained=True,cap_refusal=True,deterministic_short_tails=True)
