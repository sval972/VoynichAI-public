"""Integer facing-count conditional word-assignment reference."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import factorial,prod
from random import Random
from tools import E1505_math as old


class Limit(Exception):pass


class Budget:
    def __init__(self,check=lambda:None,entries=5000000,work=50000000):self.check=check;self.entries=0;self.work=0;self.entrycap=entries;self.workcap=work;self.graphstates=0
    def graph(self,n):
        self.graphstates+=n
        if self.graphstates>2000000:raise Limit('TOTAL_GRAPH_STATE_CAP')
    def admit(self,n):
        self.entries+=n
        if self.entries>self.entrycap:raise Limit('POLYNOMIAL_ENTRY_CAP')
    def transfer(self,n):
        self.work+=n
        if self.work>self.workcap:raise Limit('POLYNOMIAL_TRANSFER_CAP')


def facing(a,b):return (a>>1)*(b&1)


def J(states,flags):return sum(facing(flags[a],flags[b]) for a,b in zip(states,states[1:]))


def accumulate(target,j,n,s,q,delta):
    a=target.setdefault(j,[0,0,0]);a[0]+=n;a[1]+=s+delta*n;a[2]+=q+2*delta*s+delta*delta*n


def backward(g,budget):
    polynomials=[None]*g.states
    for i in range(g.states-1,-1,-1):
        if i%4096==0:budget.check()
        pos,prev,remaining=g.nodes[i];out={}
        if pos==g.n-1:
            j=facing(prev,g.last);c=old.edge(prev,g.last);out={j:[1,c,c*c]}
        else:
            for s,num,den,ch in g.children[i]:
                # Equalflagpaths: branchingnum/den product is constant over the
                # orbit. Do not attach it to alreadyunweighted pathcounts.
                dj=facing(prev,s);dc=old.edge(prev,s);budget.transfer(len(polynomials[ch]))
                for j,(n,c,q) in polynomials[ch].items():accumulate(out,j+dj,n,c,q,dc)
        budget.admit(len(out));polynomials[i]=out
    return polynomials


def forward(g,budget):
    polys=[{} for _ in g.nodes];polys[g.root]={0:[1,0,0]};out={}
    for i,(pos,prev,remaining) in enumerate(g.nodes):
        if i%4096==0:budget.check()
        poly=polys[i];budget.admit(len(poly))
        if pos==g.n-1:
            for j,(n,c,q) in poly.items():accumulate(out,j+facing(prev,g.last),n,c,q,old.edge(prev,g.last))
        else:
            for s,num,den,ch in g.children[i]:
                budget.transfer(len(poly))
                for j,(n,c,q) in poly.items():accumulate(polys[ch],j+facing(prev,s),n,c,q,old.edge(prev,s))
        polys[i]=None
    return out


def closed(poly,chord):return {j:[n,c+chord*n,q+2*chord*c+chord*chord*n] for j,(n,c,q) in poly.items()}


class Reference:
    def __init__(self,g,audit,budget):
        self.g=g;self.audit=audit;self.back=backward(g,budget);root=self.back[g.root];peer=forward(g,budget);assert root==peer
        self.polynomial=closed(peer if audit else root,g.chord);total=sum(v[0] for v in root.values());counts=g.nodes[g.root][2];independent=prod(factorial(sum(counts[i:i+4]))//prod(factorial(n) for n in counts[i:i+4]) for i in range(0,len(counts),4));assert total==independent and g.unique_assignments%total==0
        self.flagpaths=total;self.word_lift=g.unique_assignments//total;self.actual_J=J(g.row['states'],g.flags);n,c,q=self.polynomial[self.actual_J];assert n>0 and q*n>=c*c
        self.count=n;self.expected=F(c,n);self.variance=F(q*n-c*c,n*n);self.unconditional_expected=F(sum(v[1] for v in self.polynomial.values()),total)
        assert self.unconditional_expected==old.uniform.expected(g.row,g.flags,audit)[2]

    def draw(self,seed):
        rng=Random(seed);g=self.g;row=g.row;out=list(row['states']);pools=defaultdict(list)
        for p in range(1,len(out)-1):pools[row['lengths'][p],g.flags[out[p]]].append(out[p])
        pools={key:sorted(v) for key,v in pools.items()};node=g.root;remaining=self.actual_J
        for pos in range(1,len(out)-1):
            previous=g.nodes[node][1];choices=[]
            for s,num,den,ch in g.children[node]:
                dj=facing(previous,s);count=self.back[ch].get(remaining-dj,[0,0,0])[0]
                if count:choices.append((s,ch,dj,count))
            total=sum(x[3] for x in choices);assert total==self.back[node][remaining][0];ticket=rng.randrange(total)
            if self.audit:
                cumulative=0
                for s,ch,dj,count in choices:
                    cumulative+=count
                    if ticket<cumulative:break
            else:
                for s,ch,dj,count in choices:
                    if ticket<count:break
                    ticket-=count
            bag=pools[row['lengths'][pos],s];out[pos]=bag.pop(rng.randrange(len(bag)));remaining-=dj;node=ch
        assert remaining==facing(g.nodes[node][1],g.last) and J(out,g.flags)==self.actual_J
        assert out[0]==row['states'][0] and out[-1]==row['states'][-1] and Counter(out)==Counter(row['states'])
        return out


def selfcheck(audit):
    flags=[0,1,2,3,0];rows=[dict(states=[0,1,2,3,4],lengths=[2]*5),dict(states=[0,1,2,3,0,1],lengths=[2,2,3,2,3,2]),dict(states=[0,0,2,0,3],lengths=[2]*5),dict(states=[1,2],lengths=[2]*2)];checked=0;variable=0
    # Include allpermutations to expose at leastone conditionalC-variable class.
    base=dict(states=[0,1,2,3,0,2,3],lengths=[2]*7);rows.append(base);rows.append(dict(states=[1,0,0,4,2,3,1],lengths=[2]*7));nontrivial_lift=False
    for row in rows:
        g=old.Graph(row,flags,audit);ref=Reference(g,audit,Budget());peer=Reference(old.Graph(row,flags,not audit),not audit,Budget());assert ref.polynomial==peer.polynomial;assignments=old.tiny_assignments(row);hist=Counter((J(s,flags),old.uniform.parts(s,flags,audit)[2]) for s in assignments)
        assert ref.word_lift*ref.flagpaths==len(assignments);nontrivial_lift |=ref.word_lift>1
        for j,(n,c,q) in ref.polynomial.items():
            assert n*ref.word_lift==sum(v for (jj,C),v in hist.items() if jj==j)
            assert c*ref.word_lift==sum(C*v for (jj,C),v in hist.items() if jj==j) and q*ref.word_lift==sum(C*C*v for (jj,C),v in hist.items() if jj==j)
            subset=[s for s in assignments if J(s,flags)==j];densities=[]
            T=[[F(2,3),F(5,7)],[F(7,5),F(3,2)]]
            for s in subset:
                density=prod(T[flags[a]>>1][flags[b]&1] for a,b in zip(s,s[1:]));densities.append(density)
            assert len(set(densities))==1;checked+=len(subset)
        subset=[s for s in assignments if J(s,flags)==ref.actual_J]
        assert ref.expected==F(sum(old.uniform.parts(s,flags,audit)[2] for s in subset),len(subset))
        if ref.variance>0:
            variable+=1;tilts=[F(2)**old.uniform.parts(s,flags,audit)[2] for s in subset];mean=sum((w*old.uniform.parts(s,flags,audit)[2] for w,s in zip(tilts,subset)),F())/sum(tilts,F());assert mean>ref.expected
        for seed in range(40):assert ref.draw(seed)==peer.draw(seed) in subset
    assert variable>0 and nontrivial_lift
    try:Reference(old.Graph(rows[0],flags,audit),audit,Budget(entries=1))
    except Limit:pass
    else:raise AssertionError('polynomial cap accepted')
    return dict(exhaustive_wholeword_assignments=checked,conditional_variable_owned_cases=variable,integer_prefix_suffix_equal=True,path_lift_multiplicity=True,nontrivial_duplicate_word_lift=True,all_J_current_squared_moments=True,facing_strength_constancy=True,unconditional_fraction_identity=True,uniform_conditional_reference=True,integer_sampler_replay=True,positive_outward_bias_control=True,duplicate_variablelength_endwords=True,polynomial_cap_refused=True)


def owned_stress(audit):
    flags=[0,1,2,3];body=[0,0,1,1,2,2,3,3]*3;row=dict(states=[0]+body+[3],lengths=[2]+[2,3]*12+[2]);g=old.Graph(row,flags,audit);budget=Budget();r=Reference(g,audit,budget)
    for seed in range(39):assert J(r.draw(seed),flags)==r.actual_J
    return dict(status='OWNED_STRESS_PASS',states=g.states,polynomial_entries=budget.entries,transfers=budget.work,conditional_count=str(r.count),expected_exact=str(r.expected),variance_exact=str(r.variance),sourcepayload_reads=0)
