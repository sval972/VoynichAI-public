from collections import Counter
from tools.hand_stock_audit import check
from tools.three_stock_bounds import fit


def test_private_and_single_hand_controls():
    def interval(words):
        c=Counter(words)
        cert=fit(c)
        check(cert,c)
        return cert["lower"][0],cert["upper"]
    words=[chr(0x400+i) for i in range(136)]
    assert all(interval(part)[1]<=44 for part in (words[:68],words[68:]))
    assert interval(words)[0]>44
    assert interval(words[:133])[0]>44
