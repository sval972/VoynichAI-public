from tools.book_iv_source_pilot import Passage, ALPHABET, crypt
from tools.book_iv_known_key import inverse, lock, ROWS


def test_decode_fixed_salt_and_printed_exceptions():
    clear = ALPHABET * 2
    assert all(c in ROWS[inverse("test")[v]] for c, v in zip(clear, crypt(clear, "test", "iv")))
    assert {c for c in ALPHABET if len(ROWS[c]) > 1} == set("bsi")


def test_overlap_truncation_and_whole_word_disagreement():
    ident = {c:c for c in ALPHABET}
    rows = [Passage("a", "one", ["aaa", "de"]), Passage("b", "one", ["aaa", "d", "e"])]
    row = lock(rows, ident, "aaa", 2)
    assert row["candidates"] == 2 and row["address"] == "one" and row["location"] is None
    assert row["letters"] == ["d","e"] and row["word_spans"] == []
    row = lock([Passage("a","one",["aaaa"])], ident, "aa", 2)
    assert row["candidates"] == 3 and row["letters"] == [None,None]
    assert lock(rows, ident, "", 2)["candidates"] is None
