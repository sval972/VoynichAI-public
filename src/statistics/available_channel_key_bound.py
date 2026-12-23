"""Relax factors using only targets unused anywhere in the partial key.

Local completions may disagree between factors; this is an upper score bound,
not a posterior, a unique key, or a claim of historical decipherment.
"""
from fractions import Fraction as F
from itertools import permutations
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.compiled_length_channel_key import CompiledLengthChannelKey
from src.statistics.partial_channel_key_bound import PartialChannelKeyBound,pattern

class AvailableChannelKeyBound(PartialChannelKeyBound):
    def __init__(self,compiled):
        if type(compiled) not in (CompiledChannelKey,CompiledLengthChannelKey):raise ValueError('explicit qualified unrestricted or supplied-length graph only')
        self.graph=compiled;self.K=compiled.K;self.factor_cache={}

    def factor(self,term,key):
        p,roles=pattern(term);fixed=tuple(key[i] for i in roles);available=tuple(v for v in range(self.K) if v not in key);signature=(p,fixed,available)
        if signature not in self.factor_cache:
            unknown=[i for i,v in enumerate(fixed) if v is None];best=None
            for choice in permutations(available,len(unknown)):
                assignment=list(fixed)
                for i,v in zip(unknown,choice):assignment[i]=v
                weight=self.graph.weights[tuple(assignment[i] for i in p)]
                best=weight if best is None or weight>best else best
            assert best is not None
            self.factor_cache[signature]=best
        return self.factor_cache[signature]

    def evaluate(self,key):
        if type(self.graph) is CompiledChannelKey:return super().evaluate(key)
        key=self.partial(key);g=self.graph;factors={}
        for feature,terms in g.features.items():
            w=F(1)
            for term in terms:w*=self.factor(term,key)
            factors[feature]=w
        records=[];joint_mass=joint_best=F(1)
        for c,target,nodes in zip(g.compiled,g.lengths,g.length_nodes):
            dp=[{} for _ in range(c['n']+1)];dp[0]['',0]=(F(1),F(1))
            for i in range(c['n']):
                for (h,L),(mass,best) in dp[i].items():
                    for end,plain,indices,ch,last,feature in nodes[i].get((h,L),()):
                        state=(last,L+len(plain));oldmass,oldbest=dp[end].get(state,(F(0),F(0)));w=ch*factors[feature];dp[end][state]=(oldmass+mass*w,max(oldbest,best*w))
            terminal=[v for (h,L),v in dp[-1].items() if L==target];mass=sum((v[0] for v in terminal),F(0));best=max((v[1] for v in terminal),default=F(0));records.append(dict(total_mass=mass,best_path_product=best));joint_mass*=mass;joint_best*=best
        return dict(partial_key=list(key),records=records,total_mass=joint_mass,best_path_product=joint_best)
