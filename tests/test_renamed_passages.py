from fractions import Fraction
from itertools import permutations, product
from src.statistics import renamed_passages as study


def test_exact_conditional_probability_by_exhaustion():
    a,b='aabbbb','abbbbb'
    target=study.code(a+b,False)
    possibilities=list(product(set(permutations(a)),set(permutations(b))))
    p=Fraction(sum(study.code(x+y,True)==target for x,y in possibilities),len(possibilities))
    assert p==study.chance(study.margins(a+b))==study.chance(study.margins(a+b),True)
    assert study.chance(study.margins('abcdefabcdef'))==Fraction(1,720)


def test_bijection_and_an_uninformative_frame():
    assert study.code('ababacdecgdf',False)==study.code('121213453746',True)
    assert study.code('ababacdecgdf',False)!=study.code('121213453747',True)
    assert not study.rich(study.margins('abcdefghijkl'))


def test_ordinal_gaps_duplicates_and_layout_changes():
    rows={('f2','f2r','f2r.'+k):list('abcdef') for k in ['1','2','4','5','A.5','6','A.7']}
    _,pairs=study.frames(rows)
    assert list(pairs)==[('f2','f2r','f2r.1','f2r.2')]


def test_unique_recognition_requires_unique_catalogue_match():
    a,b=('g','p','1','2'),('h','q','1','2')
    assert study.positive({a:(0,1)}, {a:(0,1),b:(0,1)}, {a,b})['unique']==0
