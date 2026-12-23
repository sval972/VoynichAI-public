"""Safe local-factor relaxation of a partial injective key; score bounds only.

Assignments outside a factor are deliberately ignored. Different factors may
choose incompatible completions, making the bound loose but never too small.
No historical-language, plaintext-mode or key-uniqueness certificate is implied.
"""
from fractions import Fraction as F
from itertools import product
from src.statistics.compiled_channel_key import CompiledChannelKey


def pattern(values):
    roles=[];indices=[]
    for v in values:
        if v not in roles:roles.append(v)
        indices.append(roles.index(v))
    return tuple(indices),tuple(roles)


class PartialChannelKeyBound:
    def __init__(self,compiled):
        if not isinstance(compiled,CompiledChannelKey):raise ValueError('qualified compiled channel graph required')
        self.graph=compiled;self.K=compiled.K;self.maxima={}
        for term,w in compiled.weights.items():
            p,roles=pattern(term)
            for mask in product((False,True),repeat=len(roles)):
                signature=tuple(v if take else None for v,take in zip(roles,mask))
                k=(p,signature)
                if k not in self.maxima or w>self.maxima[k]:self.maxima[k]=w

    def partial(self,key):
        if not isinstance(key,(tuple,list)) or len(key)!=self.K:raise ValueError('one entry per base letter')
        fixed=[v for v in key if v is not None]
        if any(type(v)is not int or not 0<=v<self.K for v in fixed) or len(fixed)!=len(set(fixed)):raise ValueError('partial literal injective index map')
        return tuple(key)

    def factor(self,term,key):
        p,roles=pattern(term)
        return self.maxima[p,tuple(key[v] for v in roles)]

    def evaluate(self,key):
        key=self.partial(key);g=self.graph
        terms={term for ts in g.features.values() for term in ts}
        local={term:self.factor(term,key) for term in terms};factors={}
        for feature,ts in g.features.items():
            w=F(1)
            for term in ts:w*=local[term]
            factors[feature]=w
        records=[];joint_mass=joint_best=F(1)
        for c in g.compiled:
            n=c['n'];states=[{} for _ in range(n+1)]
            for h in c['reach'][n]:states[n][h]=(F(1),F(1))
            for i in range(n-1,-1,-1):
                for h in sorted(c['reach'][i]):
                    mass=best=F(0)
                    for end,plain,pidx,channel,last,feature in c['nodes'][i][h]:
                        tail_mass,tail_best=states[end][last];w=channel*factors[feature]
                        mass+=w*tail_mass;best=max(best,w*tail_best)
                    states[i][h]=(mass,best)
            mass,best=states[0][''];records.append(dict(total_mass=mass,best_path_product=best));joint_mass*=mass;joint_best*=best
        return dict(partial_key=list(key),records=records,total_mass=joint_mass,best_path_product=joint_best)

    def search(self,objective,order=None,width=6,cap=1000):
        if objective not in ('total_mass','best_path_product'):raise ValueError('explicit score objective')
        if type(width)is not int or width<1 or type(cap)is not int or cap<1:raise ValueError('positive literal width/cap')
        order=list(range(self.K)) if order is None else order
        if not isinstance(order,(tuple,list)) or any(type(v)is not int for v in order) or sorted(order)!=list(range(self.K)):raise ValueError('complete base-index assignment order')
        key=list(range(self.K));lower=self.graph.evaluate(key,cache=False)[objective]
        root=[None]*self.K;upper=self.evaluate(root)[objective];frontier=[(root,upper)];evaluated=1;discard=F(0);trace=[];termination='complete_or_dominated'
        for depth,position in enumerate(order):
            active=[(p,u) for p,u in frontier if u>lower]
            if not active:frontier=[];break
            required=len(active)*(self.K-depth)
            if evaluated+required>cap:frontier=active;termination='cap_before_layer';break
            children=[]
            for p,u in active:
                used={v for v in p if v is not None}
                for target in range(self.K):
                    if target in used:continue
                    child=list(p);child[position]=target;b=self.evaluate(child)[objective];evaluated+=1
                    assert b<=u
                    if depth==self.K-1:
                        if b>lower or b==lower and tuple(child)<tuple(key):lower=b;key=child
                    else:children.append((child,b))
            children=[(p,u) for p,u in children if u>lower]
            children.sort(key=lambda z:(-z[1],tuple(-1 if v is None else v for v in z[0])))
            dropped=children[width:]
            if dropped:discard=max(discard,max(u for p,u in dropped))
            frontier=children[:width]
            trace.append(dict(depth=depth+1,required=required,evaluated=evaluated,incumbent_key=list(key),lower_bound=lower,discarded_upper_bound=discard,frontier=[dict(partial_key=p,upper_bound=u) for p,u in frontier]))
        remaining=max((u for p,u in frontier),default=F(0));upper=max(lower,discard,remaining)
        return dict(key=key,objective=objective,lower_bound=lower,upper_bound=upper,global_score_certified=upper==lower,discarded_upper_bound=discard,frontier_upper_bound=remaining,evaluated_nodes=evaluated,width=width,cap=cap,assignment_order=list(order),termination=termination,trace=trace,certificate_scope='chosen graph score only; no lex-minimum, unique key, recovered message or historical cipher claim')
