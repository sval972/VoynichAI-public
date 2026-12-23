import unittest
from src.corpus.strict_script_correspondence import convert_literal,inventory,tokenizable


class CorrespondenceTests(unittest.TestCase):
    def test_basic_vowel(self):self.assertEqual(convert_literal('a','IAST_TO_DEVA')['output'],'अ')
    def test_basic_consonant_vowel(self):self.assertEqual(convert_literal('ka','IAST_TO_DEVA')['output'],'क')
    def test_final_consonant(self):self.assertEqual(convert_literal('k','IAST_TO_DEVA')['output'],'क्')
    def test_synthetic_series(self):self.assertEqual(convert_literal('कखग','DEVA_TO_IAST')['output'],'kakhaga')
    def test_anusvara(self):self.assertEqual(convert_literal('कं','DEVA_TO_IAST')['output'],'kaṃ')
    def test_retroflex(self):self.assertEqual(convert_literal('ḍa','IAST_TO_DEVA')['output'],'ड')
    def test_vocalic_r(self):self.assertEqual(convert_literal('ṛ','IAST_TO_DEVA')['output'],'ऋ')
    def test_conjunct(self):self.assertEqual(convert_literal('क्ष','DEVA_TO_IAST')['output'],'kṣa')
    def test_ascii_foreign_x(self):self.assertEqual(convert_literal('x','IAST_TO_DEVA')['reason'],'SOURCE_REPERTOIRE')
    def test_foreign_greek(self):self.assertEqual(convert_literal('β','IAST_TO_DEVA')['reason'],'SOURCE_REPERTOIRE')
    def test_mixed_script(self):self.assertEqual(convert_literal('कx','DEVA_TO_IAST')['reason'],'SOURCE_REPERTOIRE')
    def test_no_space_gluing(self):self.assertEqual(convert_literal('ka ka','IAST_TO_DEVA')['reason'],'SOURCE_REPERTOIRE')
    def test_digit_not_word(self):self.assertEqual(convert_literal('1','IAST_TO_DEVA')['reason'],'SOURCE_REPERTOIRE')
    def test_markup_not_suspension(self):self.assertEqual(convert_literal('a<k>','IAST_TO_DEVA')['reason'],'SOURCE_REPERTOIRE')
    def test_uppercase_alias_not_silently_folded(self):self.assertEqual(convert_literal('A','IAST_TO_DEVA')['classification'],'REFUSED')
    def test_empty(self):self.assertEqual(convert_literal('','IAST_TO_DEVA')['reason'],'EMPTY_INPUT')
    def test_bound(self):self.assertEqual(convert_literal('aaaa','IAST_TO_DEVA',3)['reason'],'INPUT_BOUND')
    def test_word_can_be_nonsense(self):
        r=convert_literal('kakaka','IAST_TO_DEVA');self.assertEqual(r['classification'],'ACCEPTED_LITERAL_ROUNDTRIP');self.assertTrue(r['not_language_or_phonetic_truth'])
    def test_explicit_direction(self):
        with self.assertRaises(ValueError):convert_literal('a','AUTO')
    def test_typed_values(self):
        with self.assertRaises(ValueError):convert_literal(1,'IAST_TO_DEVA')
    def test_inventory_rejects_danda(self):self.assertFalse(tokenizable('|',inventory('iast')))
    def test_nonexact_alias_preserved_in_rejection(self):
        r=convert_literal('A','IAST_TO_DEVA');self.assertEqual(r['input'],'A');self.assertEqual(r.get('attempted_reverse'),'a')
