"""Exact history-aware path score; no finite-deck likelihood claim."""
from fractions import Fraction as F
from itertools import product
from src.statistics.component_channel_graph import ComponentChannelGraph
from src.statistics.context_reading_graph import value

class TrigramChannelGraph(ComponentChannelGraph):
    def __init__(self,book,start,transition,rate,trigrams=None,q=F(17,36),enabled=True):
        super().__init__(book,start,transition,rate,q,enabled)
        self.order=2 if trigrams is None else 3
        self.width=self.order-1
        if trigrams is not None:
            expected=set(product(self.alphabet,repeat=3))
            if not isinstance(trigrams,dict) or set(trigrams)!=expected:
                raise ValueError('complete triple weights required')
            self.trigrams={k:value(v) for k,v in trigrams.items()}
        else:self.trigrams=None
        self.histories=('',)+tuple(self.alphabet)
        if self.width==2:self.histories+=tuple(''.join(p) for p in product(self.alphabet,repeat=2))

    def history_factor(self,history,plain):
        if history not in self.histories or not isinstance(plain,str) or any(a not in self.alphabet for a in plain):
            raise ValueError('literal supported history and plaintext')
        weight=F(1)
        for a in plain:
            if not history:weight*=self.start[a]
            elif len(history)==1:weight*=self.transition[(history[-1],a)]
            else:weight*=self.trigrams[(history[-2],history[-1],a)]
            history=(history+a)[-self.width:]
        return weight,history

    def stream_mass(self,edges,n,stream):
        if not isinstance(stream,str):raise ValueError('literal stream')
        forward=[{} for _ in range(n+1)];forward[0][0]=F(1)
        for i in range(n):
            for j,mass in forward[i].items():
                history=stream[max(0,j-self.width):j]
                for end,plain,channel in edges[i]:
                    if stream.startswith(plain,j):
                        k=j+len(plain)
                        if k<=len(stream):
                            w,_=self.history_factor(history,plain)
                            forward[end][k]=forward[end].get(k,F(0))+mass*w*channel
        return forward[n].get(len(stream),F(0))

    def parse(self,tokens):
        edges,n=self.edges(tokens);states=[{} for _ in range(n+1)]
        for history in self.histories:states[n][history]=(1,F(1),F(1),1,'','')
        for i in range(n-1,-1,-1):
            for history in self.histories:
                count=0;total=F(0);best=None;best_paths=0;minimum=maximum=None
                for end,plain,channel in edges[i]:
                    w,last=self.history_factor(history,plain);w*=channel
                    c,m,s,k,lo,hi=states[end][last]
                    if not c:continue
                    count+=c;total+=w*m;score=w*s;low=plain+lo;high=plain+hi
                    if best is None or score>best:best=score;best_paths=k;minimum=low;maximum=high
                    elif score==best:best_paths+=k;minimum=min(minimum,low);maximum=max(maximum,high)
                states[i][history]=(count,total,best,best_paths,minimum,maximum)
        count,total,best,best_paths,lo,hi=states[0]['']
        mass=self.stream_mass(edges,n,lo) if count else F(0)
        assert not count or 0<mass<=total and best<=mass
        return dict(tokens=list(tokens),paths=count,total_weight=total,best_path_weight=best,best_paths=best_paths,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=bool(count) and lo==hi,selected_plaintext=lo,selected_stream_weight=mass,selected_stream_conditional_mass=mass/total if count else None,score_scope='history-aware ideal component/separator score; not finite-deck likelihood or maximum aggregated plaintext')
