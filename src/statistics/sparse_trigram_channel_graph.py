"""Exact reachable-history graph; no beam or probability pruning."""
from fractions import Fraction as F
from src.statistics.trigram_channel_graph import TrigramChannelGraph

class SparseTrigramChannelGraph(TrigramChannelGraph):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs);self._exact_factor_cache={};self.last_reachability=None
    def history_factor(self,history,plain):
        if not isinstance(history,str) or not isinstance(plain,str):raise ValueError('literal supported history and plaintext')
        key=(history,plain)
        if key not in self._exact_factor_cache:self._exact_factor_cache[key]=super().history_factor(history,plain)
        return self._exact_factor_cache[key]
    def reachable(self,edges,n):
        reach=[set() for _ in range(n+1)];reach[0].add('')
        for i in range(n):
            for history in reach[i]:
                for end,plain,channel in edges[i]:
                    assert channel>0
                    reach[end].add((history+plain)[-self.width:])
        return reach
    def parse(self,tokens):
        edges,n=self.edges(tokens);reach=self.reachable(edges,n);states=[{} for _ in range(n+1)]
        self.last_reachability=dict(nodes=n+1,reachable_states=sum(len(r) for r in reach),full_history_states=(n+1)*len(self.histories),histories=[sorted(r) for r in reach])
        for history in reach[n]:states[n][history]=(1,F(1),F(1),1,'','')
        for i in range(n-1,-1,-1):
            for history in sorted(reach[i]):
                count=0;total=F(0);best=None;best_paths=0;minimum=maximum=None
                for end,plain,channel in edges[i]:
                    w,last=self.history_factor(history,plain);w*=channel;c,m,s,k,lo,hi=states[end][last]
                    if not c:continue
                    count+=c;total+=w*m;score=w*s;low=plain+lo;high=plain+hi
                    if best is None or score>best:best=score;best_paths=k;minimum=low;maximum=high
                    elif score==best:best_paths+=k;minimum=min(minimum,low);maximum=max(maximum,high)
                states[i][history]=(count,total,best,best_paths,minimum,maximum)
        count,total,best,best_paths,lo,hi=states[0][''];mass=self.stream_mass(edges,n,lo) if count else F(0)
        assert not count or 0<mass<=total and best<=mass
        return dict(tokens=list(tokens),paths=count,total_weight=total,best_path_weight=best,best_paths=best_paths,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=mass,selected_stream_conditional_mass=mass/total if count else None,score_scope='history-aware ideal component/separator score; not finite-deck likelihood or maximum aggregated plaintext')
