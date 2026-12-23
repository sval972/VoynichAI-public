"""Finite conditional placement partitions for frozen four-state word factors."""
from bisect import bisect_right
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import permutations,product
import json
from math import exp,factorial,fsum,isfinite,log
from random import Random
from tools import E1504_math as uniform
from tools import E1500_math as previous


class StateCap(Exception):pass


def edge(a,b):return (a>>1)*(b&1)-(a&1)*(b>>1)


def matrices(F):
    d=[[float(F[a>>1][b&1]) for b in range(4)] for a in range(4)]
    r=[[.5*(d[a][b]+d[b][a]) for b in range(4)] for a in range(4)]
    assert all(isfinite(x) and x>0 for T in (d,r) for row in T for x in row)
    return dict(DIRECTED=d,REVERSIBLE=r)


class Graph:
    def __init__(self,row,flags,audit,cap=400000,budget=lambda:None):
        self.row,self.flags=row,flags;n=len(row['states']);self.n=n
        pools=uniform.body_pools(row);lengths=list(pools);self.length_index={l:i for i,l in enumerate(lengths)}
        self.body_lengths=[self.length_index[row['lengths'][i]] for i in range(1,n-1)]
        counts=tuple(sum(flags[row['states'][p]]==s for p in pools[l]) for l in lengths for s in range(4))
        root=(1,flags[row['states'][0]],counts);self.last=flags[row['states'][-1]]
        self.chord=edge(self.last,root[1]);found={root};transitions={}
        def children(node):
            position,previous,remaining=node
            if position==n-1:return []
            base=4*self.body_lengths[position-1];den=sum(remaining[base:base+4]);assert den>0
            result=[]
            for s in range(4):
                num=remaining[base+s]
                if not num:continue
                after=list(remaining);after[base+s]-=1
                result.append((s,num,den,(position+1,s,tuple(after))))
            return result
        def admit(node):
            if node in found:return False
            found.add(node)
            if len(found)%1024==0:budget()
            if len(found)>cap:raise StateCap(f'LINE_STATE_CAP:{cap+1}')
            return True
        if audit:
            queue=[root]
            for node in queue:
                choices=children(node);transitions[node]=choices
                for s,num,den,child in choices:
                    if admit(child):queue.append(child)
        else:
            def visit(node):
                choices=children(node);transitions[node]=choices
                for s,num,den,child in choices:
                    if admit(child):visit(child)
            try:visit(root)
            finally:visit=None  # Break the recursive closure cycle before releasing a DAG.
        self.nodes=sorted(found);index={x:i for i,x in enumerate(self.nodes)};self.root=index[root]
        self.children=[[(s,num,den,index[child]) for s,num,den,child in transitions[node]] for node in self.nodes]
        self.states=len(self.nodes)
        h=sha256();h.update(json.dumps([self.last,self.body_lengths],separators=(',',':')).encode())
        for node,choices in zip(self.nodes,self.children,strict=True):h.update(json.dumps([node,choices],separators=(',',':')).encode())
        self.hash=h.hexdigest()
        unique=1
        for positions in pools.values():
            numer=factorial(len(positions));denom=1
            for count in Counter(row['states'][p] for p in positions).values():denom*=factorial(count)
            assert numer%denom==0;unique*=numer//denom
        self.unique_assignments=unique


class Partition:
    def __init__(self,graph,matrix,audit,budget=lambda:None):
        self.g,self.T,self.audit=graph,matrix,audit;n=graph.states;self.z=[0.]*n;self.c=[0.]*n;self.row_error=0.
        assert (graph.n-1)*max(abs(log(x)) for row in matrix for x in row)<600
        for i in range(n-1,-1,-1):
            if i%4096==0:budget()
            position,previous,remaining=graph.nodes[i]
            if position==graph.n-1:
                self.z[i]=matrix[previous][graph.last];self.c[i]=self.z[i]*edge(previous,graph.last);continue
            zs=[];cs=[]
            for s,num,den,child in graph.children[i]:
                coefficient=num/den*matrix[previous][s]
                zs.append(coefficient*self.z[child]);cs.append(coefficient*(self.c[child]+edge(previous,s)*self.z[child]))
            self.z[i]=fsum(zs);self.c[i]=fsum(cs)
        backward=self.z[graph.root];back_c=self.c[graph.root]
        # Independent forward sum includes every labelled-state path and its moment.
        weights=[0.]*n;moments=[0.]*n;weights[graph.root]=1.;terminal=[];terminal_c=[]
        for i,(position,previous,remaining) in enumerate(graph.nodes):
            if i%4096==0:budget()
            if position==graph.n-1:
                value=matrix[previous][graph.last]
                terminal.append(value*weights[i]);terminal_c.append(value*(moments[i]+weights[i]*edge(previous,graph.last)));continue
            for s,num,den,child in graph.children[i]:
                value=num/den*matrix[previous][s]
                weights[child]+=value*weights[i];moments[child]+=value*(moments[i]+weights[i]*edge(previous,s))
        forward,forward_c=fsum(terminal),fsum(terminal_c)
        assert backward>0 and forward>0 and isfinite(backward) and isfinite(forward)
        self.partition_error=abs(forward-backward)/backward
        self.moment_error=abs(forward_c/forward-back_c/backward)
        assert self.partition_error<=1e-10 and self.moment_error<=1e-10
        self.mass=forward if audit else backward;self.log_mass=log(self.mass)
        self.expected_current=(forward_c/forward if audit else back_c/backward)+graph.chord

    def observed_log_factor(self,states):
        flags=[self.g.flags[i] for i in states]
        return fsum(log(self.T[a][b]) for a,b in zip(flags,flags[1:]))

    def draw(self,rng):
        row=self.g.row;out=list(row['states']);pools=defaultdict(list)
        for i in range(1,len(out)-1):pools[row['lengths'][i],self.g.flags[out[i]]].append(out[i])
        pools={key:sorted(xs) for key,xs in pools.items()};node=self.g.root
        for position in range(1,len(out)-1):
            previous=self.g.nodes[node][1];choices=self.g.children[node];ps=[num/den*self.T[previous][s]*self.z[child]/self.z[node] for s,num,den,child in choices]
            error=abs(fsum(ps)-1);self.row_error=max(self.row_error,error);assert error<=1e-10
            cumulative=[];total=0.
            for p in ps:total+=p;cumulative.append(total)
            cumulative[-1]=1.;u=rng.random()
            selected=next(j for j,p in enumerate(cumulative) if u<p) if self.audit else bisect_right(cumulative,u)
            state,num,den,child=choices[selected];bag=pools[row['lengths'][position],state];assert len(bag)==num
            out[position]=bag.pop(rng.randrange(len(bag)));node=child
        assert self.g.nodes[node][0]==len(out)-1 and out[0]==row['states'][0] and out[-1]==row['states'][-1] and Counter(out)==Counter(row['states'])
        return out

    def path_probability(self,states):
        row=self.g.row;pools=defaultdict(Counter)
        for i in range(1,len(states)-1):pools[row['lengths'][i],self.g.flags[row['states'][i]]][row['states'][i]]+=1
        probability=1.;node=self.g.root
        for position in range(1,len(states)-1):
            state=self.g.flags[states[position]];previous=self.g.nodes[node][1]
            s,num,den,child=next(c for c in self.g.children[node] if c[0]==state)
            bag=pools[row['lengths'][position],state];copies=bag[states[position]];assert copies>0
            probability*=num/den*self.T[previous][s]*self.z[child]/self.z[node]*copies/num
            bag[states[position]]-=1;node=child
        return probability


def logsum(xs):return previous.profile.prior.logsum(xs)


def mixture(row,log_weights,partitions):
    numerator=logsum(w+p.observed_log_factor(row['states']) for w,p in zip(log_weights,partitions,strict=True))
    denominator=logsum(w+p.log_mass for w,p in zip(log_weights,partitions,strict=True));base=logsum(log_weights)
    probabilities=[exp(w+p.log_mass-denominator) for w,p in zip(log_weights,partitions,strict=True)]
    assert abs(fsum(probabilities)-1)<1e-10
    expected=fsum(p*c.expected_current for p,c in zip(probabilities,partitions,strict=True))
    assert numerator-denominator-log(partitions[0].g.unique_assignments)<=1e-10
    return dict(conditional=numerator-denominator,full=numerator-base,conditioned_H=denominator-base,
        class_probabilities=probabilities,expected_current=expected,log_partition_mixture=denominator)


def tiny_assignments(row):
    pools=uniform.body_pools(row);plans=[sorted(set(permutations(row['states'][i] for i in positions))) for positions in pools.values()]
    result=[]
    for choices in product(*plans):
        out=list(row['states'])
        for positions,values in zip(pools.values(),choices,strict=True):
            for i,w in zip(positions,values,strict=True):out[i]=w
        result.append(out)
    return result


def selfcheck(audit):
    # Two distinct frozen-style matrices and nonuniform word factors/profile weights.
    tables=[matrices([[1.7,.6],[.5,1.4]]),matrices([[1.2,.85],[.8,1.1]])]
    rows=[dict(source_index=0,group='owned',states=[1,0,2,3],lengths=[2]*4),
        dict(source_index=1,group='owned',states=[0,1,2,3,0,1],lengths=[2,2,3,2,3,2]),
        dict(source_index=2,group='owned',states=[0,0,2,0,3],lengths=[2]*5)]
    flags=[0,1,2,3]
    for row in rows:
        graph=Graph(row,flags,audit);peer=Graph(row,flags,not audit);assert graph.hash==peer.hash and graph.states==peer.states
        assignments=tiny_assignments(row);assert len(assignments)==graph.unique_assignments
        log_weights=[log(.4)+fsum(log((.2,.1,.3,.4)[s]) for s in row['states']),log(.6)+fsum(log((.1,.3,.2,.4)[s]) for s in row['states'])]
        for law in ('DIRECTED','REVERSIBLE'):
            parts=[Partition(graph,t[law],audit) for t in tables];opposite=[Partition(peer,t[law],not audit) for t in tables]
            for p in parts:
                factors=[exp(p.observed_log_factor(ws)) for ws in assignments]
                assert abs(fsum(factors)/len(factors)-p.mass)<1e-12
                exact=fsum(weight*uniform.parts(ws,flags,audit)[2] for weight,ws in zip(factors,assignments,strict=True))/fsum(factors)
                assert abs(exact-p.expected_current)<1e-12
            densities=[]
            for ws in assignments:
                given=dict(row,states=ws);value=mixture(given,log_weights,parts)
                densities.append(exp(value['conditional'])/len(assignments))
                assert abs(value['full']-value['conditional']-value['conditioned_H'])<1e-12
                for p in parts:assert abs(p.path_probability(ws)-exp(p.observed_log_factor(ws))/p.mass/len(assignments))<1e-12
                sampled=fsum(q*p.path_probability(ws) for q,p in zip(value['class_probabilities'],parts,strict=True))
                assert abs(sampled-densities[-1])<1e-12
            assert abs(fsum(densities)-1)<1e-12
            for seed in range(25):
                for a,b in zip(parts,opposite,strict=True):assert a.draw(Random(seed))==b.draw(Random(seed)) in assignments
        if row['source_index']==0:
            assert Partition(graph,tables[0]['REVERSIBLE'],audit).expected_current>0
    for n in (2,3):
        row=dict(states=list(range(n)),lengths=[2]*n);g=Graph(row,flags,audit)
        for law in ('DIRECTED','REVERSIBLE'):
            p=Partition(g,tables[0][law],audit);assert abs(mixture(row,[0.],[p])['conditional'])<1e-12
    try:Graph(rows[1],flags,audit,cap=1)
    except StateCap:pass
    else:raise AssertionError('state cap refusal')
    return dict(complete_remaining_count_DAG=True,independent_DFS_BFS_hashes=True,exhaustive_word_assignment_partitions=True,
        independent_forward_backward=True,exact_conditional_current_moments=True,duplicate_word_lift=True,
        mixture_class_weights_include_partition=True,nonuniform_word_factors=True,mixture_assignment_normalized=True,
        full_order_H_decomposition=True,nonzero_conditional_reversible_current=True,two_three_word_zero_order_score=True,
        independent_sampler_replay=True,conditional_sampler_word_probabilities=True,state_cap_refused=True)


def owned_stress(audit):
    # One balanced long bag and a complete2257line synthetic task; no manuscript body.
    flags=[0,1,2,3];body=[0,0,1,1,2,2,3,3]*3
    row=dict(states=[0]+body+[3],lengths=[2]+[2,3]*12+[2]);g=Graph(row,flags,audit)
    peer=Graph(row,flags,not audit);assert g.hash==peer.hash
    matrix=matrices([[1.7,.6],[.5,1.4]])['DIRECTED'];p=Partition(g,matrix,audit)
    small=dict(states=[0,1,2,3,0,1,2,3],lengths=[2]*8);short=Graph(small,flags,audit)
    task_states=g.states+2256*short.states;assert task_states<=2000000
    for seed in range(39):p.draw(Random(seed))
    return dict(long_bag_body_words=24,long_bag_states=g.states,full_owned_lines=2257,full_owned_summed_states=task_states,
        graph_hash=g.hash,partition_relative_error=p.partition_error,current_absolute_error=p.moment_error,sampling_row_error=p.row_error,
        no_native_or_config_reads=True)
