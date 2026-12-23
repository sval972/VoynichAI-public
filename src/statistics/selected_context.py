"""E092 fixed-family selection replay and abstention-only exact ratios."""
from fractions import Fraction
ARMS=['PREFIX','BALANCED','BIBLE']
def selected_ranks(model_ratios):
 assert list(model_ratios)==ARMS and all(len(v)==100 for v in model_ratios.values())
 maxima=[max(model_ratios[a][i] for a in ARMS) for i in range(100)];winners=[[a for a in ARMS if model_ratios[a][i]==maxima[i]] for i in range(100)];chosen=winners[0][0];actual=maxima[0];naive=1+sum(r>=actual for r in model_ratios[chosen][1:]);adjusted=1+sum(r>=actual for r in maxima[1:]);assert adjusted>=naive
 return dict(actual_winners=winners[0],displayed_winner=chosen,naive_rank_numerator=naive,selection_aware_rank_numerator=adjusted,denominator=100,rank_change=adjusted-naive),winners,maxima

def abstention_ratio(bos_count,segments):
 if bos_count<0 or segments<0:raise ValueError('Negative count')
 return Fraction(20,bos_count+20)**segments
