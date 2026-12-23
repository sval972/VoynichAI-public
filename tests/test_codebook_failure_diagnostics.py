import unittest,copy
from src.statistics.codebook_failure_diagnostics import CodebookFailureInventory as I

class FailureInventory(unittest.TestCase):
    def test_supported_concat(self):self.assertEqual(I({'ab':['x']}).classify('abab')['paths'],1)
    def test_outside_inventory(self):self.assertEqual(I({'a':['x']}).classify('az')['category'],'OUTSIDE_CHARACTER_INVENTORY')
    def test_known_start_block(self):self.assertEqual(I({'ab':['x']}).classify('ba')['category'],'KNOWN_CHARACTERS_BLOCKED_AT_START')
    def test_known_dead_end(self):self.assertEqual(I({'ab':['x']}).classify('aba')['category'],'KNOWN_CHARACTERS_DEAD_END')
    def test_multiple_labels(self):self.assertEqual(I({'a':['x','y']}).classify('aa')['paths'],4)
    def test_duplicate_label_canonical(self):self.assertEqual(I({'a':['x','x']}).classify('aa')['paths'],1)
    def test_longest_reachable_prefix(self):self.assertEqual(I({'ab':['x'],'aba':['y']}).classify('ababaa')['farthest_reachable_cut'],5)
    def test_label_invariant(self):self.assertEqual(I({'ab':['x','y']}).classify('abab'),I({'ab':['q','r']}).classify('abab'))
    def test_repeated_codeword_paths(self):self.assertEqual(I({'a':['x'],'aa':['y']}).classify('aaa')['paths'],3)
    def test_unicode_codepoints(self):self.assertEqual(I({'α':['x']}).classify('α☃')['outside_positions'],[dict(index=1,character='☃')])
    def test_empty_identity(self):self.assertEqual(I({'a':['x']}).classify('')['paths'],1)
    def test_input_preserved(self):
        book={'a':['x','y']};before=copy.deepcopy(book);I(book).classify('aa');self.assertEqual(book,before)
    def test_nonliteral_rejected(self):
        for w in (None,[],42):
            with self.assertRaises(ValueError):I({'a':['x']}).classify(w)
    def test_overlength_rejected(self):
        with self.assertRaises(ValueError):I({'a':['x']}).classify('a'*257)
    def test_empty_book_rejected(self):
        with self.assertRaises(ValueError):I({})
    def test_empty_glyph_rejected(self):
        with self.assertRaises(ValueError):I({'':['x']})
    def test_bad_labels_rejected(self):
        with self.assertRaises(ValueError):I({'a':['']})
    def test_forward_cuts(self):self.assertEqual(I({'ab':['x']}).classify('ababa')['reachable_cuts'],[0,2,4])
    def test_unknown_middle(self):self.assertEqual(I({'a':['x']}).classify('aza')['remaining_suffix'],'za')
    def test_character_set_exact(self):self.assertEqual(I({'ab':['x'],'ba':['y']}).characters,frozenset('ab'))
if __name__=='__main__':unittest.main()
