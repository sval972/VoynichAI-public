"""Exact missing-space marginal and rendering uncertainty; no vocabulary."""
from fractions import Fraction
import math
from src.statistics.exact_char_prior import ExactCharPrior,EOS,fraction_record

def logadd(a,b):
    if a==-math.inf:return b
    if b==-math.inf:return a
    hi=max(a,b);return hi+math.log1p(math.exp(min(a,b)-hi))

class SoftBoundaryPrior:
    def __init__(self,model):
        self.prior=ExactCharPrior(model)
        if self.prior.order!=2 or ' ' not in self.prior.outcomes:raise ValueError('Fixed order2 prior with explicit ASCII SPACE required')
        self.letters={c for c in self.prior.outcomes if len(c)==1 and c!=' '};self.logs={}
    def validate(self,text):
        if not isinstance(text,str) or not text or any(c not in self.letters for c in text):raise ValueError('Nonempty supported non-space literal letters required')
    def exact(self,text):
        self.validate(text);states={self.prior.initial():dict(mass=Fraction(1),best=Fraction(1),count=1,witnesses=[()])};peak=1
        for i,c in enumerate(text):
            following={}
            for context,old in states.items():
                for gap in ([False] if i==0 else [False,True]):
                    ctx,p=self.prior.chunk(context,(' ' if gap else '')+c);mass=old['mass']*p;best=old['best']*p;witnesses=[cuts+((i,) if gap else ()) for cuts in old['witnesses']]
                    if ctx not in following:following[ctx]=dict(mass=mass,best=best,count=old['count'],witnesses=witnesses)
                    else:
                        row=following[ctx];row['mass']+=mass
                        if best>row['best']:row.update(best=best,count=old['count'],witnesses=witnesses)
                        elif best==row['best']:row['count']+=old['count'];row['witnesses']=sorted(set(row['witnesses']+witnesses),key=lambda cuts:cuts+(len(text),))[:2]
            states=following;peak=max(peak,len(states));assert peak<=2
        mass=Fraction(0);best=None;count=0;witnesses=[]
        for context,row in states.items():
            stop=self.prior.probability(context,EOS);mass+=row['mass']*stop;value=row['best']*stop;cuts=[w+(len(text),) for w in row['witnesses']]
            if best is None or value>best:best=value;count=row['count'];witnesses=cuts
            elif value==best:count+=row['count'];witnesses=sorted(set(witnesses+cuts))[:2]
        assert 0<best<=mass<=1
        return dict(marginal_probability=fraction_record(mass),maximum_rendering_probability=fraction_record(best),best_rendering_count=count,best_cut_witnesses=[list(w) for w in witnesses],admissible_renderings=1<<(len(text)-1),peak_forward_states=peak,no_dictionary_used=True,no_truth_received=True)
    def logemission(self,context,text):
        value=0.0
        for c in text:
            pair=(context,c)
            if pair not in self.logs:
                p=self.prior.probability(context,c);self.logs[pair]=math.log(p.numerator)-math.log(p.denominator)
            value+=self.logs[pair];context=(context+(c,))[-2:]
        return context,value
    def log_mass(self,text):
        self.validate(text);states={self.prior.initial():0.0}
        for i,c in enumerate(text):
            following={}
            for context,value in states.items():
                for gap in ([False] if i==0 else [False,True]):
                    ctx,weight=self.logemission(context,(' ' if gap else '')+c);following[ctx]=logadd(following.get(ctx,-math.inf),value+weight)
            states=following
        answer=-math.inf
        for context,value in states.items():
            pair=(context,EOS)
            if pair not in self.logs:
                p=self.prior.probability(context,EOS);self.logs[pair]=math.log(p.numerator)-math.log(p.denominator)
            answer=logadd(answer,value+self.logs[pair])
        return answer
