"""V3 normalized log accumulation; exact probability/witness logic remains V2."""
import math
from src.statistics.exact_char_prior import EOS
from src.statistics.soft_boundary_prior_v2 import SoftBoundaryPrior as ExactV2,logadd

class SoftBoundaryPrior(ExactV2):
    def log_mass(self,text):
        self.validate(text);states={self.prior.initial():0.0};scales=[]
        for i,c in enumerate(text):
            following={}
            for context,value in states.items():
                for gap in ([False] if i==0 else [False,True]):
                    ctx,weight=self.logemission(context,(' ' if gap else '')+c);following[ctx]=logadd(following.get(ctx,-math.inf),value+weight)
            norm=-math.inf
            for value in following.values():norm=logadd(norm,value)
            scales.append(norm);states={ctx:value-norm for ctx,value in following.items()}
        final=-math.inf
        for context,value in states.items():
            pair=(context,EOS)
            if pair not in self.logs:
                p=self.prior.probability(context,EOS);self.logs[pair]=math.log(p.numerator)-math.log(p.denominator)
            final=logadd(final,value+self.logs[pair])
        return math.fsum(scales+[final])
