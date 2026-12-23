"""Maximum rendering only; unchanged missing-space model and exact V2 witnesses."""
from fractions import Fraction
from src.statistics.exact_char_prior import EOS,fraction_record
from src.statistics.soft_boundary_prior_v3 import SoftBoundaryPrior

class SoftBoundaryViterbi(SoftBoundaryPrior):
    def viterbi(self,text):
        self.validate(text);states={self.prior.initial():dict(best=Fraction(1),count=1,witnesses=[()])};peak=1
        for i,c in enumerate(text):
            following={}
            for context,old in states.items():
                for gap in ([False] if i==0 else [False,True]):
                    ctx,p=self.prior.chunk(context,(' ' if gap else '')+c);best=old['best']*p;witnesses=[cuts+((i,) if gap else ()) for cuts in old['witnesses']]
                    if ctx not in following or best>following[ctx]['best']:following[ctx]=dict(best=best,count=old['count'],witnesses=witnesses)
                    elif best==following[ctx]['best']:
                        row=following[ctx];row['count']+=old['count'];row['witnesses']=sorted(set(row['witnesses']+witnesses),key=lambda cuts:cuts+(len(text),))[:2]
            states=following;peak=max(peak,len(states));assert peak<=2
        best=None;count=0;witnesses=[]
        for context,row in states.items():
            value=row['best']*self.prior.probability(context,EOS);cuts=[w+(len(text),) for w in row['witnesses']]
            if best is None or value>best:best=value;count=row['count'];witnesses=cuts
            elif value==best:count+=row['count'];witnesses=sorted(set(witnesses+cuts))[:2]
        return dict(maximum_rendering_probability=fraction_record(best),best_rendering_count=count,best_cut_witnesses=[list(w) for w in witnesses],admissible_renderings=1<<(len(text)-1),peak_forward_states=peak,no_dictionary_used=True,no_truth_received=True,total_marginal_not_computed=True)
