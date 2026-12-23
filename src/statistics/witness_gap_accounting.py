"""Exact descriptive accounting, with no subset adequacy test or new model flag."""
from fractions import Fraction as F
from collections import Counter,defaultdict
CORE=('source_index','locus','page','group','fold')

def D(m,audit=False):
    for key in ('K','N','first','last','interior_total','numerator','denominator'):assert type(m[key]) is int
    assert 3<=m['K']<=64 and 0<m['N']<=4096 and min(m['first'],m['last'])>0 and m['interior_total']>=m['K']-2
    assert m['N']==m['first']+m['last']+m['interior_total'] and m['denominator']==m['K']-2
    assert m['numerator']==m['first']*m['denominator']-m['interior_total']
    return F((m['K']-1)*m['first']+m['last']-m['N'],m['K']-2) if audit else F(m['numerator'],m['denominator'])

def validate(samples,observed,split,expected=None):
    old={};ix=set();loci=set()
    for r in observed:
        key=r['source_index'],r['locus'];assert key not in old and key[0] not in ix and key[1] not in loci
        ix.add(key[0]);loci.add(key[1]);old[key]=r
    result=[];seen=set()
    for r in samples['rows']:
        key=r['source_index'],r['locus'];assert key in old and key not in seen;seen.add(key)
        assert all(r[k]==old[key][k] for k in CORE)
        assert type(r['source_index'])is int and type(r['fold'])is int and 0<=r['fold']<5
        assert split[r['group']]['split']=='train' and r['page'] in split[r['group']]['pages']
        assert len(r['samples'])==39;original=old[key]['observed'];D(original)
        for m in r['samples']:D(m);assert (m['K'],m['N'])==(original['K'],original['N'])
        result.append(dict(**{k:r[k] for k in CORE},observed=original,samples=r['samples'],analysis_role='train'))
    assert seen==old.keys()
    if expected is not None:assert (len(result),len({r['group'] for r in result}))==expected
    return sorted(result,key=lambda r:r['source_index'])

def readiness(a,b):
    x={r['locus']:r for r in a};y={r['locus']:r for r in b};assert len(x)==len(a) and len(y)==len(b)
    common=x.keys()&y.keys()
    for locus in common:assert all(x[locus][k]==y[locus][k] for k in ('page','group','fold'))
    ng=len({x[l]['group'] for l in common})
    return dict(ZL_lines=len(a),IT_lines=len(b),common_loci=len(common),common_groups=ng,ZL_only_loci=len(x.keys()-y.keys()),IT_only_loci=len(y.keys()-x.keys()),ready=len(common)>=100 and ng>=10)

def calculate(frame,audit=False):
    groups=Counter(r['group'] for r in frame);G=len(groups);out=[]
    for r in frame:
        obs=D(r['observed'],audit);ref=sum((D(m,audit) for m in r['samples']),F(0))/39
        residual=sum((obs-D(m,True) for m in r['samples']),F(0))/39 if audit else obs-ref
        n=sum(s['group']==r['group'] for s in frame) if audit else groups[r['group']]
        out.append(dict(**{k:r[k] for k in CORE},analysis_role='train',observed_D=obs,reference_mean_D=ref,residual=residual,weight=F(1,G*n)))
    assert sum((r['weight'] for r in out),F(0))==1
    return out

def source_summary(rows,audit=False):
    observed=sum((r['weight']*r['observed_D'] for r in rows),F(0));reference=sum((r['weight']*r['reference_mean_D'] for r in rows),F(0))
    if audit:
        by=defaultdict(list)
        for r in rows:by[r['group']].append(r['residual'])
        gap=sum((sum(v,F(0))/len(v) for v in by.values()),F(0))/len(by)
    else:gap=sum((r['weight']*r['residual'] for r in rows),F(0))
    assert observed-reference==gap
    return dict(lines=len(rows),groups=len({r['group'] for r in rows}),observed_D=observed,mean_reference_D=reference,mean_reference_gap=gap)

def decompose(a,b,audit=False):
    x={r['locus']:r for r in a};y={r['locus']:r for r in b};c=x.keys()&y.keys();components=dict(same_locus_value=F(0),shared_weight=F(0),ZL_only=F(0),IT_only=F(0));ledger=[]
    for locus in sorted(x.keys()|y.keys()):
        left=x.get(locus);right=y.get(locus);terms={k:F(0) for k in components}
        if left is not None and right is not None:
            assert all(left[k]==right[k] for k in ('page','group','fold'))
            wa,wb=left['weight'],right['weight'];ra,rb=left['residual'],right['residual']
            terms['shared_weight']=(wa-wb)*(ra+rb)/2
            terms['same_locus_value']=wa*ra-wb*rb-terms['shared_weight'] if audit else (wa+wb)*(ra-rb)/2
        elif left is not None:terms['ZL_only']=left['weight']*left['residual']
        else:terms['IT_only']=-right['weight']*right['residual']
        for k,v in terms.items():components[k]+=v
        ledger.append(dict(locus=locus,ZL=None if left is None else {k:left[k] for k in (*CORE,'weight','residual')},IT=None if right is None else {k:right[k] for k in (*CORE,'weight','residual')},contributions=terms))
    sa=source_summary(a,audit);sb=source_summary(b,audit);delta=sa['mean_reference_gap']-sb['mean_reference_gap'];residual=sum(components.values(),F(0))-delta;assert residual==0
    mass=sum(map(abs,components.values()),F(0))
    return dict(sources=dict(ZL_EVA=sa,IT_EVA=sb),delta_ZL_minus_IT=delta,components=components,identity_residual=residual,
        absolute_component_shares={k:abs(v)/mass if mass else None for k,v in components.items()},signed_delta_shares={k:v/delta if delta else None for k,v in components.items()},ledger=ledger)

def encode(x):
    if isinstance(x,F):return dict(numerator=x.numerator,denominator=x.denominator,value=float(x))
    if isinstance(x,dict):return {k:encode(v) for k,v in x.items()}
    if isinstance(x,list):return [encode(v) for v in x]
    return x
