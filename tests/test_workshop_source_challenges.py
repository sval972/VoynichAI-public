from collections import Counter
from itertools import chain

from src.statistics.naibbe_table_audit import TABLES
from tools.workshop_source_challenges import encode, load_sources, permute_positions, plaintext_plan
from tools.workshop_spelling_opportunity import spellings


def test_published_sources_have_complete_cells():
    latin, cells = load_sources()
    assert "plin" in latin
    assert all(("suffix", table, "z") in cells for table in TABLES)


def test_known_cells_follow_section_and_plaintext():
    # Distinct visible markers recover every chosen table and input letter independently.
    cells = {(role, table, letter): role[0] + str(i) + letter
             for role in ("unigram", "prefix", "suffix")
             for i, table in enumerate(TABLES) for letter in "abc"}
    latin = "abccba" * 500
    plan = plaintext_plan(latin, [4, 5] * 42, 7)
    assert plan == plaintext_plan(latin, [4, 5] * 42, 7)
    for width in (3, 6):
        book, sections = encode(plan, cells, width, 13, {("a", "p"): 2})
        assert len(sections) == 3
        for i, (plain, written) in enumerate(zip(plan, book)):
            subset = sections[i // 40]
            assert len(set(subset)) == width
            assert len(plain) == len(written)
            for unit, word in zip(plain, written):
                assert word[2::3] == unit
                assert word[::3] == ("u" if len(unit) == 1 else "ps")
                assert all(TABLES[int(n)] in subset for n in word[1::3])


def test_reassigned_book_preserves_lengths_and_position_inventories():
    book = [("a", "b", "c"), ("d", "e", "f", "g"), ("h", "i")]
    shuffled = permute_positions(book, 2)
    assert book != shuffled
    assert list(map(len, book)) == list(map(len, shuffled))
    for slots in (lambda w: w[:1], lambda w: w[-1:], lambda w: w[1:-1]):
        assert Counter(chain.from_iterable(map(slots, book))) == Counter(
            chain.from_iterable(map(slots, shuffled)))


def test_spelling_changes_one_published_glyph_per_word():
    assert spellings("ckho") == {"ckho", "ckha"}
    assert spellings("chsh") == {"chsh", "shsh", "chch"}
    assert spellings("eeii") == {"eeii", "eeeii", "eeiii", "eii", "eei"}
    assert spellings("eeii", allow_contraction=False) == {"eeii", "eeeii", "eeiii"}
