from src.statistics import anonymous_language_controls as study


def test_separated_classes_and_held_books():
    names=[l+'_'+b for l in study.LANGS for b in study.BOOKS for i in range(2)]+['MED']*8+['ITTB']*8+['GOTHIC']*6
    classes=[study.EXTERNAL.get(n,n.split('_')[0]) for n in names]
    matrix=[[int(a!=b) for b in classes] for a in classes]
    r=study.evaluate(matrix,names)
    assert r['passes'] and r['challenge']['GOTHIC']['any_eligible']==0
    assert r['zero_false_per_class_ceiling']['Latin']['max_zero_false_eligible']==8


def test_equal_distances_cannot_pass_absence_or_oracle():
    names=[l+'_'+b for l in study.LANGS for b in study.BOOKS for i in range(2)]+['MED']*8+['ITTB']*8+['GOTHIC']*6
    r=study.evaluate([[0]*len(names) for _ in names],names)
    assert not r['passes'] and r['challenge']['GOTHIC']['ambiguous']==6
    assert r['zero_false_per_class_ceiling']['Arabic']['max_zero_false_eligible']==0
