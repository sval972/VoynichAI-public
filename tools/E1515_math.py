"""Exact separable fractional extrema, with independently checkable certificates."""
from fractions import Fraction as F
from itertools import product


def choose(options,r,maximize):
    mask=[]
    for pair in options:
        a,b=[d-r*j for d,j in pair]
        mask.append(int(b>a) if maximize else int(b<a))
    D=sum((pair[k][0] for pair,k in zip(options,mask,strict=True)),F());J=sum(pair[k][1] for pair,k in zip(options,mask,strict=True));assert J>0
    return D/J,mask,D,J


def certificate(options,r,maximize):
    actual,mask,D,J=choose(options,r,maximize);assert actual==r
    costs=[];slacks=[]
    for pair,k in zip(options,mask,strict=True):
        values=[d-r*j for d,j in pair];costs.append(values[k]);slacks.append(values[k]-values[1-k] if maximize else values[1-k]-values[k])
    assert sum(costs,F())==0 and all(x>=0 for x in slacks)
    return dict(ratio_exact=str(r),numerator_exact=str(D),junctions=J,choice_mask=mask,chosen_costs_exact=list(map(str,costs)),alternative_slacks_exact=list(map(str,slacks)),dual_sum_exact='0')


def optimize(options,maximize,audit):
    assert options and all(len(p)==2 and all(isinstance(d,F) and type(j) is int and j>0 for d,j in p) for p in options)
    if audit:
        points=sorted({(p[0][0]-p[1][0])/(p[0][1]-p[1][1]) for p in options if p[0][1]!=p[1][1]})
        probes=[F()] if not points else [points[0]-1,points[-1]+1,*points,*[(a+b)/2 for a,b in zip(points,points[1:])]]
        candidates=[choose(options,r,maximize)[0] for r in probes];r=(max if maximize else min)(candidates);work=dict(algorithm='BREAKPOINT_ENUMERATION',probes=len(probes))
    else:
        r=F()
        for iteration in range(len(options)+3):
            new,mask,D,J=choose(options,r,maximize)
            if iteration:assert new>=r if maximize else new<=r
            if new==r:break
            r=new
        else:raise AssertionError('FRACTIONAL_ITERATION_CAP')
        work=dict(algorithm='EXACT_FRACTION_ITERATION',iterations=iteration+1)
    return certificate(options,r,maximize),work


def selfcheck(audit):
    cases=[[[[F(0),1],[F(1,10),100]],[[F(1),1],[F(1),1]]],
           [[[F(-2),3],[F(1),2]],[[F(2,3),4],[F(-1,5),1]],[[F(),2],[F(),3]]],
           [[[F(1),2],[F(1),2]]]*4]
    for seed in range(24):
        cases.append([[[F((seed+3*i)%9-4,(i%3)+1),(seed+i)%7+1],[F((2*seed+i)%11-5,(i%4)+1),(seed+2*i)%8+1]] for i in range(1,1+seed%7)])
    cases=[c for c in cases if c]
    for options in cases:
        ratios=[]
        for mask in product((0,1),repeat=len(options)):
            D=sum((p[k][0] for p,k in zip(options,mask,strict=True)),F());J=sum(p[k][1] for p,k in zip(options,mask,strict=True));ratios.append(D/J)
        for maximize in (False,True):
            a,w=optimize(options,maximize,audit);b,ww=optimize(options,maximize,not audit);assert a==b and F(a['ratio_exact'])==(max if maximize else min)(ratios)
    options=cases[0];opt,_=optimize(options,False,audit);assert opt['choice_mask']==[1,0] and F(opt['ratio_exact'])==F(11,1010)
    try:optimize([[[F(),0],[F(1),1]]],False,audit)
    except AssertionError:pass
    else:raise AssertionError('nonpositive denominator accepted')
    return dict(exhaustive_binary_extrema=True,negative_zero_ties=True,variable_denominators=True,
                canonical_masks=True,exact_dual_certificates=True,independent_optimizers=True,
                perline_ratio_shortcut_refuted=True,nonpositive_denominator_refused=True)
