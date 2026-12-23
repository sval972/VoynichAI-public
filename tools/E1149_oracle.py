"""Independent source margins, exact original-row tilt and backward count law."""
import math
from fractions import Fraction as F
from collections import Counter
import numpy as np
from tools.E1124_line_oracle import LineOracle
from tools.E1112_word_oracle import S,END
from tools.E1131_sampling_oracle import SamplingOracle

class TiltOracle:
    def __init__(self,snapshot,fit):
        self.base=LineOracle(snapshot);self.glyphs=self.base.glyphs;self.bias={u:F(p) for u,p in fit['bias_exact'].items()};assert self.bias[END]==1 and min(self.bias.values())>0;raw={u:self.base.first[u]*self.bias[u] for u in self.glyphs};total=sum(raw.values());self.first={u:p/total for u,p in raw.items()};self.cache={}
    def row(self,h):
        h=tuple(h)
        if h==(S,S):return self.first
        if h not in self.cache:
            old=self.base.row(h);normalizer=sum(p*self.bias[u] for u,p in old.items());self.cache[h]={u:p*self.bias[u]/normalizer for u,p in old.items()}
        return self.cache[h]
    def score(self,line):
        state=(S,line[0]);terms=[math.log(float(self.first[line[0]]))]
        for u in [*line[1:],END]:terms.append(math.log(float(self.row(state)[u])));state=(state[-1],u)
        return math.fsum(terms)

def verify_fit(snapshot,profile,fit):
    base=LineOracle(snapshot);bias={u:F(v) for u,v in fit['bias_exact'].items()};us=(*snapshot['alphabet'],END);globalrows={tuple(r['context']):r['counts'] for r in snapshot['c2']};classrows={tuple(r['context']):r['counts'] for r in profile['c2']};assert classrows.keys()<=globalrows.keys();total=sum(sum(v.values()) for v in globalrows.values());target={u:[] for u in us};predicted={u:[] for u in us};sources=[];unit=Counter()
    for h in sorted(globalrows):
        old=base.first if h==(S,S) else base.row(h);c=classrows.get(h,{});assert all(u in old for u in c);w=F(sum(globalrows[h].values()),total);n=F(sum(c.values()))+20*w;z=sum(p*bias[u] for u,p in old.items());unit.update(c);sources.append(dict(context=list(h),global_events=sum(globalrows[h].values()),class_events=sum(c.values()),global_context_weight=str(w)))
        for u in us:target[u].append(float(F(c.get(u,0))+20*w*old.get(u,F(0))));predicted[u].append(float(n*old.get(u,F(0))*bias[u]/z))
    targets=[math.fsum(target[u]) for u in us];residual=max(abs(targets[j]-math.fsum(predicted[u])) for j,u in enumerate(us));assert residual<=1e-8 and fit['source_contexts']==sources and fit['class_unit_counts']==dict(sorted(unit.items())) and fit['class_events']==sum(unit.values()) and fit['global_events']==total and 1<=fit['iterations']<=10000 and max(abs(x) for x in fit['log_bias'])<=40 and fit['max_gauged_log_update']<=1e-5;assert all(abs(a-b)<=1e-8 for a,b in zip(targets,fit['target_outcome_margins']));return residual

def engine(snapshot,fit,deadline=None):
    obj=SamplingOracle(snapshot,deadline);r=obj.rows;gs=r.gs;bias={u:float(F(v)) for u,v in fit['bias_exact'].items()};b=np.array([bias[u] for u in gs]);r.first*=b;r.first/=r.first.sum();r.glyph*=b[None,None,:];r.space*=bias[' '];r.end*=bias[END];z=r.glyph.sum(axis=2)+r.space+r.end;r.glyph/=z[:,:,None];r.space/=z;r.end/=z;r.post*=b[None,:];r.post/=r.post.sum(axis=1)[:,None];return obj
