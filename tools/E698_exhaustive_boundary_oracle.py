"""Independent explicit space subsets and direct probability products."""
from itertools import product
from fractions import Fraction
from tools.E695_independent_literal_oracle import IndependentPrior

def enumerate_renderings(text,model):
    prior=IndependentPrior(model);rows=[]
    for bits in product([False,True],repeat=len(text)-1):
        pieces=[text[0]];cuts=[]
        for i,cut in enumerate(bits,1):
            if cut:pieces.append(' ');cuts.append(i)
            pieces.append(text[i])
        cuts.append(len(text));rendered=''.join(pieces);value=prior.score(rendered);rows.append(dict(cuts=cuts,rendered_text=rendered,probability=dict(numerator=str(value.numerator),denominator=str(value.denominator))))
    return rows

def result_from_rows(rows):
    value=lambda r:Fraction(int(r['probability']['numerator']),int(r['probability']['denominator']));mass=sum((value(r) for r in rows),Fraction(0));best=max(value(r) for r in rows);tops=[r for r in rows if value(r)==best];return dict(marginal_probability=dict(numerator=str(mass.numerator),denominator=str(mass.denominator)),maximum_rendering_probability=dict(numerator=str(best.numerator),denominator=str(best.denominator)),best_rendering_count=len(tops),best_cut_witnesses=sorted(r['cuts'] for r in tops)[:2],admissible_renderings=len(rows))
