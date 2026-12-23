import math
import unittest
from src.statistics.character_entropy import entropy,reference_text,character_profile,paired_context_entropy

class CharacterEntropyTests(unittest.TestCase):
    def test_hand_calculated_overlapping_counts(self):
        p=character_profile('abab')
        self.assertEqual(p['ngram_sample_counts'],[4,3,2])
        self.assertEqual(p['char.h1'],1)
        self.assertAlmostEqual(p['char.H2'],-(2/3)*math.log2(2/3)-(1/3)*math.log2(1/3))
        self.assertEqual(p['char.H3'],1)
        self.assertEqual(p['paired_context_h2'],0)

    def test_context_marginal_not_full_unigram(self):
        self.assertEqual(entropy([1])-entropy([1,1]),-1)
        self.assertEqual(paired_context_entropy('ab'),0)

    def test_unicode_spaces_and_relabeling(self):
        text='a\u0304 a\u0304 b'
        p=character_profile(text)
        self.assertEqual(p['char.len'],7)
        self.assertEqual(p['char.size'],4)
        self.assertEqual(character_profile(text.replace(' ','#')),p)
        chars=sorted(set(text))
        mapping={c:chr(0x400+i) for i,c in enumerate(chars)}
        self.assertEqual(character_profile(''.join(mapping[c] for c in text)),p)

    def test_reader_does_not_strip_or_normalize(self):
        self.assertEqual(reference_text(' a\u0304  \r\n'.encode()),' a\u0304  ')
        for s in ['abc','abc\n\n','abc#d\n',"a'b\n",'ab\tcd\n','\n']:
            with self.assertRaises(ValueError):reference_text(s.encode())

    def test_constant_and_short_input(self):
        p=character_profile('aaaa')
        self.assertEqual(p['char.h2'],0)
        for s in ['', 'a','ab']:
            with self.assertRaises(ValueError):character_profile(s)
        with self.assertRaises(ValueError):entropy([])
        with self.assertRaises(ValueError):entropy([-1,2])

if __name__=='__main__':unittest.main()
