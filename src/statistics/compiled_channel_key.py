"""Exact fixed-topology key-dependent parse; no original encoder likelihood."""
from fractions import Fraction as F
from itertools import combinations
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph

class CompiledChannelKey:
    def __init__(self,book,start,transition,rate,streams,trigrams=None):
        base=SparseTrigramChannelGraph(book,start,transition,rate,trigrams)
        if not isinstance(streams,(list,tuple)) or not streams:raise ValueError('one or more literal message token lists')
        self.alphabet=base.alphabet;self.K=len(self.alphabet);self.width=base.width;self.order=base.order
        index={a:i for i,a in enumerate(self.alphabet)};self.index=index
        self.weights={(index[a],):w for a,w in base.start.items()}
        self.weights.update({tuple(index[a] for a in p):w for p,w in base.transition.items()})
        if base.trigrams is not None:self.weights.update({tuple(index[a] for a in p):w for p,w in base.trigrams.items()})
        self.compiled=[];self.features={};self._cache={}
        for tokens in streams:
            edges,n=base.edges(tokens);reach=base.reachable(edges,n);nodes=[{} for _ in range(n+1)]
            for i in range(n):
                for history in sorted(reach[i]):
                    local=[]
                    for end,plain,channel in edges[i]:
                        feature=(history,plain)
                        if feature not in self.features:
                            h=history;terms=[]
                            for a in plain:terms.append(tuple(index[b] for b in (h+a)[-self.order:]));h=(h+a)[-self.width:]
                            self.features[feature]=tuple(terms)
                        local.append((end,plain,tuple(index[a] for a in plain),channel,(history+plain)[-self.width:],feature))
                    nodes[i][history]=local
            self.compiled.append(dict(tokens=list(tokens),nodes=nodes,reach=reach,n=n))

    def key(self,key):
        if not isinstance(key,(tuple,list)) or any(type(v)is not int for v in key) or sorted(key)!=list(range(self.K)):raise ValueError('complete literal-index permutation')
        return tuple(key)

    def factors(self,key):
        key=self.key(key);result={}
        for feature,terms in self.features.items():
            weight=F(1)
            for term in terms:weight*=self.weights[tuple(key[v] for v in term)]
            result[feature]=weight
        return result

    def target_mass(self,c,stream,key,factors):
        if not isinstance(stream,str):raise ValueError('literal supported target')
        if any(a not in self.index for a in stream):return F(0)
        inverse=[None]*self.K
        for a,b in enumerate(key):inverse[b]=a
        target=''.join(self.alphabet[inverse[self.index[a]]] for a in stream)
        forward=[{} for _ in range(c['n']+1)];forward[0][0]=F(1)
        for i in range(c['n']):
            for j,mass in forward[i].items():
                history=target[max(0,j-self.width):j]
                for end,plain,pidx,channel,last,feature in c['nodes'][i].get(history,[]):
                    if target.startswith(plain,j) and j+len(plain)<=len(target):
                        k=j+len(plain);forward[end][k]=forward[end].get(k,F(0))+mass*factors[feature]*channel
        return forward[c['n']].get(len(target),F(0))

    def evaluate(self,key,cache=True):
        key=self.key(key)
        if key in self._cache:return self._cache[key]
        factors=self.factors(key);records=[];joint_mass=F(1);joint_best=F(1);joint_paths=1
        for c in self.compiled:
            n=c['n'];states=[{} for _ in range(n+1)]
            for history in c['reach'][n]:states[n][history]=(1,F(1),F(1),1,'','')
            for i in range(n-1,-1,-1):
                for history in sorted(c['reach'][i]):
                    count=0;total=F(0);best=None;bc=0;lo=hi=None
                    for end,plain,pidx,channel,last,feature in c['nodes'][i][history]:
                        f=factors[feature]*channel;number,mass,score,k,minimum,maximum=states[end][last]
                        if not number:continue
                        count+=number;total+=f*mass;s=f*score;text=''.join(self.alphabet[key[v]] for v in pidx);low=text+minimum;high=text+maximum
                        if best is None or s>best:best=s;bc=k;lo=low;hi=high
                        elif s==best:bc+=k;lo=min(lo,low);hi=max(hi,high)
                    states[i][history]=(count,total,best,bc,lo,hi)
            count,total,best,bc,lo,hi=states[0][''];selected=self.target_mass(c,lo,key,factors) if count else F(0)
            assert not count or 0<selected<=total and best<=selected
            r=dict(tokens=c['tokens'],paths=count,total_weight=total,best_path_weight=best,best_paths=bc,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/total if count else None,score_scope='compiled key-dependent ideal component/separator score; not finite-deck likelihood or maximum aggregated plaintext')
            records.append(r);joint_mass*=total;joint_best*=best if count else 0;joint_paths*=count
        result=dict(key=list(key),records=records,total_mass=joint_mass,best_path_product=joint_best,joint_paths=joint_paths)
        if cache:self._cache[key]=result
        return result

    def score(self,key,objective):
        if objective not in ('total_mass','best_path_product'):raise ValueError('explicit registered objective')
        return self.evaluate(key)[objective]

    def search(self,initial,objective,cap=20):
        key=list(self.key(initial))
        if type(cap)is not int or cap<0:raise ValueError('literal nonnegative cap')
        score=self.score(key,objective);trajectory=[dict(key=list(key),score=score,pair=None,ratio=None if not score else F(1))];proposals=0
        for _ in range(cap):
            best=score;pair=None;chosen=None
            for a,b in combinations(range(self.K),2):
                new=list(key);new[a],new[b]=new[b],new[a];s=self.score(new,objective);proposals+=1
                if s>best:best=s;pair=[a,b];chosen=new
            if chosen is None:return dict(key=key,score=score,trajectory=trajectory,converged=True,proposals=proposals,objective=objective)
            ratio=best/score if score else None;key=chosen;score=best;trajectory.append(dict(key=list(key),score=score,pair=pair,ratio=ratio))
        converged=True
        for a,b in combinations(range(self.K),2):
            new=list(key);new[a],new[b]=new[b],new[a]
            if self.score(new,objective)>score:converged=False
        return dict(key=key,score=score,trajectory=trajectory,converged=converged,proposals=proposals,objective=objective)
