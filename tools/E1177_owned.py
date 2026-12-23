"""Invented parameters with analytic geometric word-count laws; no native input."""
import math
from fractions import Fraction as F
from tools import E1177_io as io
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from src.statistics.productive_q_words import START,EOS

def snapshot(offset=0,glyphs=io.ALPHABET):
    counts={u:1000+137*((j+offset)%7) for j,u in enumerate(glyphs)};counts[' ']=19000+offset*57;counts[EOS]=3500+offset*31
    return dict(alphabet=[*glyphs,' '],forbidden_first=' ',total=sum(counts.values()),c0=[dict(role='LINE',counts=counts)],c1=[],c2=[])

def normalizers(law):
    r=law.row((START,law.glyphs[0]));stop=r[EOS]/(r[' ']+r[EOS]);continue_=1-stop
    return dict(glyphs=list(law.glyphs),maximum_word_count=64,word_count_log_probabilities=[None]+[math.log(float(stop))+(k-1)*math.log(float(continue_)) for k in range(1,65)])

def make_models():
    models={}
    for vi,view in enumerate(io.VIEWS):
        rows=[]
        for fold in range(5):
            base=snapshot(vi+fold);profiles={c:snapshot(vi+fold+delta) for c,delta in [('A',3),('B',7)]};bias={c:dict(bias_exact={u:('1' if u==EOS else str(F.from_float(1+((j+delta)%5)/11))) for j,u in enumerate([*io.ALPHABET,' ',EOS])}) for c,delta in [('A',2),('B',4)]}
            laws={'FULL_PROFILE':{c:FrozenRows(profiles[c]) for c in ('A','B')},'EMISSION_MAIN_EFFECT':{c:TiltRows(base,bias[c]) for c in ('A','B')}}
            rows.append(dict(fold=fold,profiles=profiles,global_snapshot=base,bias_fits=bias,prior_A='3/5' if fold%2 else '2/5',kernels=dict(models={m:{c:normalizers(law) for c,law in cs.items()} for m,cs in laws.items()})))
        models[view]=rows
    return models

def full_data():
    prior=io.readgz('results/E1176_v2_preparation/owned_inputs.json.gz')
    return dict(frames=prior['frames'],models=make_models(),fit_groups=prior['fit_groups'],split=prior['split'],folds=prior['folds'],owned_only=True,analytic_count_laws=True)
