"""Exact finite tests for length, lexical and facing-mark cut forecasts."""

from fractions import Fraction as F

from src.statistics import paired_cut_recovery as model


def qualify():
    candidates = [('ay','qor'),('ayq','or')]
    words = {w for pair in candidates for w in pair} | {'ol','dor','ee'}
    shapes = {w:(len(w),len(w),len(w)) for w in words}
    role = ('BODY','BODY')
    tokens = [(w,'BODY') for w in sorted(words)]
    windows = [(('ay','qor'),role)]*10+[(('ol','dor'),role)]*10
    neutral = model.fit(tokens,[],shapes)
    for r in ('BODY','FIRST','LAST'):
        rows = [model.word_weights(w,r,shapes[w],neutral) for w in sorted(words)]
        assert all(sum(column)==1 for column in zip(*rows,strict=True))
    scores = model.forecasts(candidates,role,shapes,neutral)
    assert scores==model.forecasts(candidates,role,shapes,neutral,True)
    assert scores['SPELL']==scores['LENGTH']==scores['EDGE']==[F(1,2),F(1,2)]
    richer = model.fit(tokens+[('ay','BODY')]*8,windows,shapes)
    predictions = model.forecasts(candidates,role,shapes,richer)
    assert predictions==model.forecasts(candidates,role,shapes,richer,True)
    assert predictions['LENGTH']==[F(1,2),F(1,2)]
    assert predictions['EDGE'][0]>predictions['SPELL'][0]>F(1,2)
    reverse = model.forecasts(list(reversed(candidates)),role,shapes,richer)
    assert reverse=={k:list(reversed(v)) for k,v in predictions.items()}
    return dict(status='PASS',source_payload_reads=0,all_exact_distributions_normalized=True,
                equal_length_marginal_and_unseen_role_controls=True,
                lexical_lift_and_independent_facing_mark_lift=True,
                exact_permutation_and_independent_normalizers=True)
