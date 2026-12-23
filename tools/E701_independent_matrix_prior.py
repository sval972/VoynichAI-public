"""Independent normalized two-state probability matrices, no producer DP/prior."""
import math
from tools.E695_independent_literal_oracle import IndependentPrior

class MatrixSpacePrior:
    def __init__(self,model):
        if model['order']!=2 or ' ' not in model['alphabet']:raise ValueError('Space-containing order2 model required')
        self.direct=IndependentPrior(model);self.p={}
    def probability(self,context,c):
        key=(context,c)
        if key not in self.p:self.p[key]=(10*self.direct.counts.get(context,{}).get(c,0)+1)/(10*self.direct.totals.get(context,0)+len(self.direct.alphabet))
        return self.p[key]
    def log_mass(self,text):
        if not text or ' ' in text:raise ValueError('Nonempty unspaced letters required')
        first=self.probability(('<BOS>','<BOS>'),text[0]);scales=[math.log(first)];a,b=1.0,0.0
        for i in range(1,len(text)):
            before='<BOS>' if i==1 else text[i-2];prev=text[i-1];current=text[i];ctx0=(before,prev);ctx1=(' ',prev);emit_after_space=self.probability((prev,' '),current);x=math.fsum([a*self.probability(ctx0,current),b*self.probability(ctx1,current)]);y=math.fsum([a*self.probability(ctx0,' ')*emit_after_space,b*self.probability(ctx1,' ')*emit_after_space]);normal=math.fsum([x,y]);a,b=x/normal,y/normal;scales.append(math.log(normal))
        before='<BOS>' if len(text)==1 else text[-2];stop=math.fsum([a*self.probability((before,text[-1]),'<EOS>'),b*self.probability((' ',text[-1]),'<EOS>')]);return math.fsum(scales+[math.log(stop)])
