from tools.half_wind import score, separate
from tools.half_wind_audit import maximum


def test_shared_overlapping_and_absent_components():
    assert not separate("abcde","abc","cde")
    assert not separate("abcdeabc","abc","abc")
    assert not separate("abcdefghi","xyz","ghi")
    assert separate("abcdefghi","ghi","abc")


def test_closed_cycle_and_unknown_ceiling():
    names = ["aaa","bbb","ccc","ddd","eee","fff","ggg","hhh"]
    wheel = [w for i,n in enumerate(names) for w in (n,n+names[(i+1)%8])]
    assert score(wheel,0)==(8,8)
    assert maximum(wheel,0)==8
    wheel[0] = "###"
    assert score(wheel,0,{0})==(6,8)


def test_readable_text_on_each_side_of_uncertainty():
    names = ["aaa","bbb","ccc","ddd","eee","fff","ggg","hhh"]
    wheel=[w for i,n in enumerate(names) for w in (n,n+"#"+names[(i+1)%8])]
    assert score(wheel,0)==(8,8)
