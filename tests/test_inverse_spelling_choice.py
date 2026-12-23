from collections import Counter
from src.statistics.inverse_spelling_choice import SourceModel, paths, scores, summarize


def test_all_paths_reverse_and_silence_censor():
    code={'X':('ab',),'A':('a',),'B':('b',)}
    assert paths(code,('abab',))==['ABAB','ABX','XAB','XX']
    assert paths(code,('abab',),True)==paths(code,('abab',))
    assert paths({'E':('',)},('x',)) is None


def test_source_transitions_can_override_token_counts_on_new_word():
    model=SourceModel(Counter({'QXA':90,'ABRA':40,'QB':1,'XA':3}))
    guesses=scores(['QXR','QABR'],('dummy',),model,Counter({4:50,3:1}))
    assert guesses[0]==['QXR'] and guesses[1]==['QABR'] and guesses[2]==['QABR']
    # Both proposed words are new; production transition products include the stop.
    assert model.scores('QXA')[1]>model.scores('QAX')[1]


def test_documented_collision_requires_different_lines_and_source_forms():
    def row(line,w):
        return dict(view='JOINT',key=('g','p',line),w=w,t=('a','b'),exact=True,fresh=False,n=1)
    assert summarize([row('1','X'),row('1','Q')])['JOINT/ALL']['conflicting_targets']==0
    assert summarize([row('1','X'),row('2','Q')])['JOINT/ALL']['conflicting_targets']==1
