"""Exact plaintext-length slices of the qualified ideal channel graph.

Length can be supplied in a practice diagnostic; it is not known for Voynich.
No text-length prior, encoder deck likelihood or plaintext-mode claim is made.
"""
from fractions import Fraction as F
from src.statistics.sparse_trigram_channel_graph import SparseTrigramChannelGraph

class LengthConditionedChannelGraph(SparseTrigramChannelGraph):
    def spectrum(self,tokens):
        edges,n=self.edges(tokens);forward=[{} for _ in range(n+1)];forward[0]['',0]=(1,F(1),F(1),1,'','')
        for i in range(n):
            for (history,length),(count,mass,best,best_count,minimum,maximum) in forward[i].items():
                for end,plain,channel in edges[i]:
                    factor,last=self.history_factor(history,plain);factor*=channel;key=(last,length+len(plain));c,m,s,k,lo,hi=forward[end].get(key,(0,F(0),None,0,None,None));score=best*factor;low=minimum+plain;high=maximum+plain
                    if s is None or score>s:s=score;k=best_count;lo=low;hi=high
                    elif score==s:k+=best_count;lo=min(lo,low);hi=max(hi,high)
                    forward[end][key]=(c+count,m+mass*factor,s,k,lo,hi)
        final={}
        for (history,length),(count,mass,best,k,lo,hi) in forward[n].items():
            c,m,s,j,minimum,maximum=final.get(length,(0,F(0),None,0,None,None))
            if s is None or best>s:s=best;j=k;minimum=lo;maximum=hi
            elif best==s:j+=k;minimum=min(minimum,lo);maximum=max(maximum,hi)
            final[length]=(c+count,m+mass,s,j,minimum,maximum)
        result=[]
        for length,(count,total,best,k,lo,hi) in sorted(final.items()):
            selected=self.stream_mass(edges,n,lo);assert len(lo)==length and best<=selected<=total
            result.append(dict(plaintext_length=length,tokens=list(tokens),paths=count,total_weight=total,best_path_weight=best,best_paths=k,best_plaintext_minimum=lo,best_plaintext_maximum=hi,unique_best_plaintext=lo==hi,selected_plaintext=lo,selected_stream_weight=selected,selected_stream_conditional_mass=selected/total,score_scope='exact supplied-length slice of ideal channel graph; not a learned stopping prior, finite-deck likelihood or maximum aggregated plaintext'))
        self.last_length_states=dict(nodes=n+1,states=sum(len(z) for z in forward),length_slices=len(result))
        return result

    def parse_length(self,tokens,length):
        if type(length)is not int or length<0:raise ValueError('literal nonnegative plaintext length')
        rows=self.spectrum(tokens)
        for r in rows:
            if r['plaintext_length']==length:return r
        return dict(plaintext_length=length,tokens=list(tokens),paths=0,total_weight=F(0),best_path_weight=None,best_paths=0,best_plaintext_minimum=None,best_plaintext_maximum=None,unique_best_plaintext=False,selected_plaintext=None,selected_stream_weight=F(0),selected_stream_conditional_mass=None,score_scope='exact supplied-length slice of ideal channel graph; not a learned stopping prior, finite-deck likelihood or maximum aggregated plaintext')
