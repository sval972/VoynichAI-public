from itertools import product
from math import isclose
from src.statistics.opening_word_transform import WordModel, analyze, first_word
from tests.test_marked_opener_returns import row


def test_normalization_and_marginal():
    model=WordModel(["a","ab","ab","baa"],"ab")
    for n in range(1,5):
        words=["".join(s) for s in product("ab",repeat=n)]
        assert isclose(sum(model.spelling(w) for w in words),1)
        assert isclose(sum(model.erased(w,False) for w in words),1)
        assert all(isclose(model.erased(w,True),model.erased(w,False)) for w in words)
    assert isclose(sum(model.length(n) for n in range(1,500)),1)
    assert first_word(row(1,["da","?"]))=="da"
    assert first_word(row(1,["da","?"],boundaries=["uncertain"])) is None
    assert first_word(row(14,["da"],page="f111r")) is None


def test_planted_competitors():
    for policy in ("add","replace","stock"):
        panel={}
        for i in range(120):
            base=("dai","kor","tal","sol")[i%4]
            initial={"add":"p"+base,"replace":"p"+base[1:],"stock":"peeee"}[policy]
            panel[i]=dict(group=str(i//8),words=(initial,base,base))
        result=analyze(panel,False)
        assert result==analyze(panel,True)
        assert result[{"add":"addition_favored","replace":"overwritten_or_unchanged_favored","stock":"stock_beats_both"}[policy]]
