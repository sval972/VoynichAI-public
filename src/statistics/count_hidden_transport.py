"""Frozen count-hidden observation; one fold and class per complete leaf."""
import math
from fractions import Fraction as F
from src.statistics.noninitial_transport import project as old_project
from tools.E1151_oracle import project as audit_project
from src.statistics.continuous_line import logsum
from src.statistics.count_hidden import MODELS

FIELDS=('source_index','locus','page','group','analysis_role')
def project(lines,scope,split,alphabet,audit=False):
    rows=(audit_project if audit else old_project)(lines,scope,split,alphabet);out=[]
    for r in rows:
        G=''.join(r['tail'].split(' '));assert 2<=len(G)<=4096 and len(G)==r['observed_glyphs']
        out.append(dict(**{k:r[k] for k in FIELDS},G_tail=G,glyphs=len(G)))
    return out

def integrate(folds,audit=False):
    assert len(folds)==5 and [f['fold'] for f in folds]==list(range(5));joint={};parts=[]
    for f in folds:
        prior=float(F(f['prior_A']));assert 0<prior<1;values={}
        for m in MODELS:
            xs=[math.log(prior)+f['component_logs'][m]['A'],math.log1p(-prior)+f['component_logs'][m]['B']]
            if audit:
                top=max(xs);values[m]=top+math.log(math.fsum(math.exp(x-top) for x in xs))
            else:values[m]=logsum(xs)
        parts.append(dict(fold=f['fold'],class_mixture_logs=values))
    for m in MODELS:
        xs=[f['class_mixture_logs'][m] for f in parts]
        if audit:
            top=max(xs);joint[m]=top+math.log(math.fsum(math.exp(x-top) for x in xs)/5)
        else:joint[m]=logsum(xs)-math.log(5)
    return dict(folds=parts,group_log_probabilities=joint,gain_bits=(joint[MODELS[0]]-joint[MODELS[1]])/math.log(2))

def decision(summaries):
    assert len(summaries)==2
    if all(s['mean']>.005 and s['low']>0 for s in summaries):return 'CONTEXT_COUNT_HIDDEN_TRANSPORT_SUPPORTED'
    if all(s['mean']<-.005 and s['high']<0 for s in summaries):return 'EMISSION_COUNT_HIDDEN_TRANSPORT_SUPPORTED'
    return 'COUNT_HIDDEN_TRANSPORT_UNRESOLVED'
