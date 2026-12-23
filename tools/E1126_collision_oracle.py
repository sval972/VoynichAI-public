"""Independent previous-line pair accumulation and ensemble accounting."""
from collections import Counter
from math import fsum
def independent_statistics(lines):
    previous=Counter();previous_words=0;equal=0;pairs=0;glyphs=0
    for line in lines:
        words=line.split(' ');assert len(words)>=3 and all(words);current=Counter(words)
        equal+=sum(v*previous[w] for w,v in current.items());pairs+=len(words)*previous_words
        previous.update(current);previous_words+=len(words);glyphs+=sum(len(w) for w in words)
    return dict(lines=len(lines),words=previous_words,glyphs=glyphs,types=len(previous),equal_pairs=equal,all_pairs=pairs,C=equal/pairs if pairs else None,
        mean_words=previous_words/len(lines),mean_glyphs=glyphs/len(lines),R=1-len(previous)/previous_words)
def independent_cohort(group_lines):
    entries=[dict(group=g,**independent_statistics(group_lines[g])) for g in sorted(group_lines)];cs=[r['C'] for r in entries if r['all_pairs']>0]
    return dict(groups=entries,primary_groups=len(cs),single_line_groups=len(entries)-len(cs),C=fsum(cs)/len(cs),
        **{k:fsum(r[k] for r in entries)/len(entries) for k in ('mean_words','mean_glyphs','R')})
def reference(actual,values):
    assert len(values)==39;vs=sorted(values)
    def q(p):
        position=p*38;lower=int(position);return vs[lower] if lower==38 else vs[lower]+(position-lower)*(vs[lower+1]-vs[lower])
    return dict(observed=actual,low=q(.025),high=q(.975),median=q(.5),values=values)
def independent_comparison(observed,cohorts):
    entries={k:reference(observed[k],[r[k] for r in cohorts]) for k in ('C','mean_words','mean_glyphs','R')};c=entries['C'];flag='NOT_FLAGGED_BY_THIS_CHECK'
    if c['observed']>c['high'] and c['observed']-c['median']>.001:flag='UNDER'
    if c['observed']<c['low'] and c['median']-c['observed']>.001:flag='OVER'
    return dict(flag=flag,reference=entries)
