"""Frozen prefix-only glyph-choice update; SPACE/EOS hazards unchanged."""
from collections import Counter,defaultdict
from math import log,fsum
from fractions import Fraction as F
from src.statistics.productive_q_words import START,EOS
import numpy as np

def split_prefix(line):
    if not line or line.startswith(' ') or line.endswith(' ') or '  ' in line:raise ValueError('Valid complete nonempty-word line')
    cuts=[i for i,u in enumerate(line) if u==' ']
    if len(cuts)<2:raise ValueError('Original >=3words required')
    stop=cuts[1]+1;return line[:stop],line[stop:]

class PrefixGlyph:
    def __init__(self,law,prefix):
        if not prefix.endswith(' ') or prefix.count(' ')!=2 or prefix.startswith(' ') or '  ' in prefix:raise ValueError('Exactly first2words plus separator provided')
        self.law=law;self.prefix=prefix;self.glyphs=tuple(law.glyphs);self.counts=defaultdict(Counter);self.cache={};context=(START,prefix[0])
        for u in prefix[1:]:
            if u!=' ':self.counts[context][u]+=1
            context=(context[-1],u)
        self.start_context=context
    def row(self,context):
        context=tuple(context)
        if context not in self.cache:
            p=self.law.row(context);counts=self.counts.get(context,{});total=sum(counts.values());mass=sum(p[u] for u in self.glyphs);q=dict(p)
            for u in self.glyphs:q[u]=mass*(20*p[u]/mass+counts.get(u,0))/(20+total)
            assert sum(q.values())==1 and min(q.values())>0 and sum(q[u] for u in self.glyphs)==mass
            assert all(q[u]==p[u] for u in p if u not in self.glyphs)
            self.cache[context]=q
        return self.cache[context]
    def snapshot(self):return [dict(context=list(h),counts=dict(sorted(c.items()))) for h,c in sorted(self.counts.items())]

def score(law,line):
    prefix,suffix=split_prefix(line);model=PrefixGlyph(law,prefix);before=model.snapshot();context=(START,prefix[0]);prefix_terms=[log(float(law.first[prefix[0]]))]
    for u in prefix[1:]:prefix_terms.append(log(float(law.row(context)[u])));context=(context[-1],u)
    assert context==model.start_context;events=[];base=[];local=[]
    for i,u in enumerate([*suffix,EOS]):
        p=law.row(context);q=model.row(context);glyph=u in model.glyphs;n=sum(model.counts.get(context,{}).values());c=model.counts.get(context,{}).get(u,0);lp=log(float(p[u]));lq=log(float(q[u]));base.append(lp);local.append(lq)
        if not glyph:assert lp==lq
        events.append(dict(index=i,context=list(context),unit=u,glyph=glyph,prefix_glyph_total=n,prefix_unit_count=c,GLOBAL_probability=str(p[u]),PREFIX_GLYPH_probability=str(q[u]),GLOBAL_log_probability=lp,PREFIX_GLYPH_log_probability=lq));context=(context[-1],u)
    assert before==model.snapshot();gain=fsum(b-a for a,b in zip(base,local));nonglyph=fsum(e['PREFIX_GLYPH_log_probability']-e['GLOBAL_log_probability'] for e in events if not e['glyph']);assert nonglyph==0
    return dict(provided_prefix=prefix,target_suffix=suffix,suffix_glyphs=sum(u!=' ' for u in suffix),prefix_parameters=before,events=events,GLOBAL_suffix_log_probability=fsum(base),PREFIX_GLYPH_suffix_log_probability=fsum(local),GLOBAL_prefix_log_probability=fsum(prefix_terms),gain_nats=gain,nonglyph_gain_nats=nonglyph)

def summarize(groups,seed):
    assert groups and len({g['group'] for g in groups})==len(groups);values=np.array([g['gain_bits']/g['suffix_glyphs'] for g in groups]);rng=np.random.Generator(np.random.PCG64(seed));indices=rng.integers(0,len(groups),size=(2000,len(groups)));draws=values[indices].mean(axis=1)
    return dict(indices=indices.tolist(),draws=draws.tolist(),summary=dict(mean=float(values.mean()),pooled=fsum(g['gain_bits'] for g in groups)/sum(g['suffix_glyphs'] for g in groups),negative_groups=int(np.sum(values<0)),low=float(np.quantile(draws,.025)),high=float(np.quantile(draws,.975))))

def decision(summaries):
    assert len(summaries)==2
    return 'PREFIX_GLYPH_TRANSFER_SUPPORTED' if all(s['mean']>.01 and s['low']>0 for s in summaries) else 'PREFIX_CRITERION_NOT_MET'
