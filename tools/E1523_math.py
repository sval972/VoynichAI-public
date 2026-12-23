"""Position weights on existing finite word-assignment DAGs."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import exp,fsum,isfinite,log
from random import Random
from tools import E1505_math as old


class PositionPartition:
    def __init__(self,g,weights,audit,budget=lambda:None):
        self.g,self.weights,self.audit=g,weights,audit;n=g.states;self.z=[0.]*n;self.c=[0.]*n;self.row_error=0.
        assert len(weights)==g.n and all(len(w)==4 and all(isfinite(x) and x>0 for x in w) for w in weights)
        assert g.n*max(abs(log(x)) for w in weights for x in w)<600
        for i in range(n-1,-1,-1):
            if i%4096==0:budget()
            pos,prev,remaining=g.nodes[i]
            if pos==g.n-1:self.z[i]=1.;self.c[i]=old.edge(prev,g.last);continue
            self.z[i]=fsum(num/den*weights[pos][s]*self.z[ch] for s,num,den,ch in g.children[i]);self.c[i]=fsum(num/den*weights[pos][s]*(self.c[ch]+old.edge(prev,s)*self.z[ch]) for s,num,den,ch in g.children[i])
        back=self.z[g.root];backC=self.c[g.root];v=[0.]*n;c=[0.]*n;v[g.root]=1.;terminal=[];moments=[]
        for i,(pos,prev,remaining) in enumerate(g.nodes):
            if i%4096==0:budget()
            if pos==g.n-1:terminal.append(v[i]);moments.append(c[i]+v[i]*old.edge(prev,g.last));continue
            for s,num,den,ch in g.children[i]:a=num/den*weights[pos][s];v[ch]+=a*v[i];c[ch]+=a*(c[i]+old.edge(prev,s)*v[i])
        forward=fsum(terminal);forwardC=fsum(moments);assert back>0 and forward>0 and isfinite(back) and isfinite(forward)
        self.partition_error=abs(forward-back)/back;self.moment_error=abs(forwardC/forward-backC/back);assert self.partition_error<=1e-10 and self.moment_error<=1e-10
        self.mass=forward if audit else back;self.log_mass=log(self.mass);self.expected_current=(forwardC/forward if audit else backC/back)+g.chord

    def observed_log_factor(self,states):return fsum(log(self.weights[p][self.g.flags[w]]) for p,w in enumerate(states) if 0<p<len(states)-1)

    def draw(self,rng):
        g=self.g;row=g.row;out=list(row['states']);pools=defaultdict(list)
        for p in range(1,len(out)-1):pools[row['lengths'][p],g.flags[out[p]]].append(out[p])
        pools={k:sorted(v) for k,v in pools.items()};node=g.root
        for pos in range(1,len(out)-1):
            choices=g.children[node];ps=[num/den*self.weights[pos][s]*self.z[ch]/self.z[node] for s,num,den,ch in choices];err=abs(fsum(ps)-1);self.row_error=max(err,self.row_error);assert err<=1e-10
            u=rng.random();cumulative=0.;selected=len(ps)-1
            if self.audit:
                cumulative_values=[]
                for p in ps:cumulative+=p;cumulative_values.append(cumulative)
                cumulative_values[-1]=1.;selected=next(i for i,p in enumerate(cumulative_values) if u<p)
            else:
                for j,p in enumerate(ps):
                    cumulative+=p
                    if u<cumulative:selected=j;break
            s,num,den,ch=choices[selected];bag=pools[row['lengths'][pos],s];assert len(bag)==num;out[pos]=bag.pop(rng.randrange(len(bag)));node=ch
        assert out[0]==row['states'][0] and out[-1]==row['states'][-1] and Counter(out)==Counter(row['states']);return out


def fit(rows,flags,annotations,fold,audit):
    def counter(held):return Counter((annotations[r['group']],len(r['states']),p,r['lengths'][p],flags[r['states'][p]]) for r in rows if (r['fold']==fold)==held and annotations[r['group']] in ('A','B') for p in range(1,len(r['states'])-1))
    if audit:
        total=Counter((annotations[r['group']],len(r['states']),p,r['lengths'][p],flags[r['states'][p]]) for r in rows if annotations[r['group']] in ('A','B') for p in range(1,len(r['states'])-1));cells=total-counter(True)
    else:cells=counter(False)
    base=Counter()
    for (z,N,p,L,s),n in cells.items():base[z,L,s]+=n
    groups={z:sorted({r['group'] for r in rows if r['fold']!=fold and annotations[r['group']]==z and len(r['states'])>2}) for z in ('A','B')};folds={z:sorted({r['fold'] for r in rows if r['fold']!=fold and annotations[r['group']]==z and len(r['states'])>2}) for z in ('A','B')};tokens={z:sum(n for (zz,L,s),n in base.items() if z==zz) for z in ('A','B')}
    return dict(cells=cells,base=base,groups=groups,folds=folds,tokens=tokens,passes=all(len(groups[z])>=5 and len(folds[z])>=3 and tokens[z]>=100 for z in ('A','B')))


def weights(row,z,fit):
    N=len(row['states']);out=[[1.]*4 for _ in range(N)];cs,base=fit['cells'],fit['base']
    for p in range(1,N-1):
        L=row['lengths'][p];total=sum(base[z,L,s] for s in range(4));n=sum(cs[z,N,p,L,s] for s in range(4))
        for s in range(4):b=F(2*base[z,L,s]+1,2*total+4);out[p][s]=float((cs[z,N,p,L,s]+20*b)/((n+20)*b))
    return out


def relative(row,probabilities,parts):
    assert abs(fsum(probabilities)-1)<1e-10
    assert all(p>=0 for p in probabilities)
    value=old.logsum(log(p)+part.observed_log_factor(row['states'])-part.log_mass for p,part in zip(probabilities,parts,strict=True) if p>0);assert value-log(parts[0].g.unique_assignments)<=1e-8
    return value,fsum(p*part.expected_current for p,part in zip(probabilities,parts,strict=True))


def selfcheck(audit):
    flags=[0,1,2,3,0];rows=[dict(states=[0,1,2,3,4],lengths=[2]*5),dict(states=[0,1,0,2,3,1],lengths=[2,2,3,2,3,2]),dict(states=[1,1],lengths=[2,2]),dict(states=[0,1,3],lengths=[2]*3)];checked=0
    for row in rows:
        g=old.Graph(row,flags,audit);other=old.Graph(row,flags,not audit);assert g.hash==other.hash;assignments=old.tiny_assignments(row);ws=[[[1+(p+2*s+z)%5 for s in range(4)] for p in range(len(row['states']))] for z in range(2)];parts=[PositionPartition(g,w,audit) for w in ws];opposite=[PositionPartition(other,w,not audit) for w in ws]
        for part,peer in zip(parts,opposite,strict=True):
            masses=[exp(part.observed_log_factor(s)) for s in assignments];Z=fsum(masses);assert abs(Z/len(assignments)-part.mass)<1e-10
            C=fsum(m*old.uniform.parts(s,flags,audit)[2] for m,s in zip(masses,assignments,strict=True))/Z;assert abs(C-part.expected_current)<1e-10
            for seed in range(25):assert part.draw(Random(seed))==peer.draw(Random(seed)) in assignments
        probs=[.3,.7];mass=0.
        for seq in assignments:
            r=dict(row,states=seq);value,expected=relative(r,probs,parts);mass+=exp(value)/len(assignments);checked+=1
        assert abs(mass-1)<1e-10
        assert abs(fsum(exp(relative(dict(row,states=s),[0.,1.],parts)[0])/len(assignments) for s in assignments)-1)<1e-10
        uniform=PositionPartition(g,[[1.]*4 for _ in row['states']],audit);expected=old.uniform.expected(row,flags,audit)[2];assert abs(uniform.log_mass)<1e-12 and abs(uniform.expected_current-float(expected))<1e-10
        if len(row['states'])<=3:assert all(abs(relative(row,probs,parts)[0])<1e-12 for _ in [0])
    training=[dict(group=str(i),fold=i%5,states=[0,1,2,3,4]*10,lengths=[2]*50) for i in range(20)];annotations={str(i):'A' if i%2 else 'B' for i in range(20)};a=fit(training,flags,annotations,0,False);b=fit(training,flags,annotations,0,True);assert a==b and a['passes']
    changed=[r if r['fold'] else r|dict(states=[4]*50) for r in training];assert fit(changed,flags,annotations,0,False)==a
    unseen=dict(states=[0,1,2,3],lengths=[99]*4);assert weights(unseen,'A',a)==[[1.]*4 for _ in range(4)]
    row=rows[0];g=old.Graph(row,flags,audit);d=[old.Partition(g,old.matrices(F)['DIRECTED'],audit) for F in ([[1.7,.6],[.5,1.4]],[[1.2,.85],[.8,1.1]])];W=[log(.3),log(.7)];original=old.mixture(row,W,d);value,expected=relative(row,original['class_probabilities'],d);assert abs(value-original['conditional'])<1e-10 and abs(expected-original['expected_current'])<1e-10
    w=[[1.]*4 for _ in row['states']]
    for p,s in ((1,2),(2,3),(3,1)):w[p][s]=20.
    positive=PositionPartition(g,w,audit);assert positive.expected_current>1.5 and abs(float(old.uniform.expected(row,flags,audit)[2]))<1e-12
    rescaled=PositionPartition(g,[[7*x for x in slot] for slot in w],audit);assert abs(relative(row,[1.],[positive])[0]-relative(row,[1.],[rescaled])[0])<1e-10
    return dict(exhaustive_wholeword_assignments=checked,independent_graph_hash=True,position_partitions_normalized=True,exact_current_enumeration=True,forward_backward_equal=True,shared_class_prior_normalized=True,originalD_density_identity=True,constant_and_unseen_uniform=True,duplicate_word_lift=True,sampler_replay=True,offfold_subtraction_equal=True,queryfold_leakage_refused=True,two_three_word_no_order_information=True,position_only_positive_current_control=True,component_rescaling_invariant=True)


def owned_stress(audit):
    flags=[0,1,2,3];body=[0,0,1,1,2,2,3,3]*3;row=dict(states=[0]+body+[3],lengths=[2]+[2,3]*12+[2]);g=old.Graph(row,flags,audit);w=[[1+(p+2*s)%5 for s in range(4)] for p in range(len(row['states']))];p=PositionPartition(g,w,audit)
    for seed in range(39):assert Counter(p.draw(Random(seed)))==Counter(row['states'])
    return dict(status='OWNED_STRESS_PASS',body_words=24,states=g.states,graph_hash=g.hash,partition_error=p.partition_error,current_error=p.moment_error,sampling_error=p.row_error,sourcepayload_reads=0)
