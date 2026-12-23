"""Independent rational empirical/LM whole-word densities and line accounting."""
from fractions import Fraction as F
from math import log2,fsum,log
from tools.E1112_word_oracle import OraclePrior
class WordOracle:
    def __init__(self,word_snapshot):
        self.p=OraclePrior(word_snapshot['prior'],'q');self.mass=self.p.mass('ALL',True)
        assert str(self.mass)==word_snapshot['first_q_mass']
        us,ps=self.p.first('ALL');self.lm_mass=sum(p for u,p in zip(us,ps) if u=='q');self.targets={None:self.mass,False:F(word_snapshot['adjusted_q']['False']),True:F(word_snapshot['adjusted_q']['True'])}
    def probabilities(self,word,previous):
        word=tuple(word);target=self.targets[previous];raw=self.p.probability(word,'ALL');char=self.p.lm_probability(word,'ALL')
        q=word[0]=='q';mix=raw*(target/self.mass if q else (1-target)/(1-self.mass));lm=char*(target/self.lm_mass if q else (1-target)/(1-self.lm_mass))
        assert 0<mix<=1 and 0<lm<=1
        return mix,lm
    def logs(self,words):
        mixed=[];character=[]
        for i,w in enumerate(words):
            m,l=self.probabilities(w,None if not i else words[i-1][-1]=='y')
            mixed.append((log2(m.numerator)-log2(m.denominator))*log(2));character.append((log2(l.numerator)-log2(l.denominator))*log(2))
        return mixed,character
def independent_score(mix,lm,rho,old_full,normalizers):
    rho=F(rho);count=log(float(rho))+(len(mix)-1)*log(float(1-rho));raw=dict(LMRESET=old_full['LMRESET'],CONT=old_full['CONT'],MIXRESET=count+fsum(mix))
    conditioned={m:value-normalizers[m] for m,value in raw.items()};loss={m:-value/log(2) for m,value in conditioned.items()};unconditional={m:-value/log(2) for m,value in raw.items()}
    gains=dict(MIX_over_LM=loss['LMRESET']-loss['MIXRESET'],MIX_over_CONT=loss['CONT']-loss['MIXRESET'],CONT_over_LM=loss['LMRESET']-loss['CONT'])
    word_gains=[(a-b)/log(2) for a,b in zip(mix,lm)]
    assert abs(raw['LMRESET']-count-fsum(lm))<=1e-9 and abs(gains['MIX_over_LM']-fsum(word_gains))<=1e-9
    return dict(full_log_probabilities=raw,eligible_log_probabilities=conditioned,losses_bits=loss,unconditioned_losses_bits=unconditional,gains_bits=gains,
        geometric_count_logfactor=count,word_spelling_gains_bits=word_gains,stopping_cancellation_residual=gains['MIX_over_LM']-fsum(word_gains),
        accounting_residual=gains['MIX_over_LM']-gains['MIX_over_CONT']-gains['CONT_over_LM'])
