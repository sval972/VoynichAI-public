import unittest
from src.corpus.ivtff_origin_ledger import origin_ledger as f
from src.corpus.ivtff import text_view
class Tests(unittest.TestCase):
    def test_literals(self):
        d=f('a.b,c');self.assertEqual([b['source_kind'] for b in d['boundaries']],['SOURCE_PERIOD','SOURCE_COMMA'])
    def test_drawing_period(self):
        d=f('a<->b');self.assertEqual(d['cleaned_text'],'a.b');self.assertEqual(d['boundaries'][0]['source_kind'],'DRAWING_SEPARATOR');self.assertEqual(d['boundaries'][0]['legacy_boundary_type'],'certain')
    def test_internal_comment(self):
        d=f('a<!note>b');self.assertEqual(d['cleaned_text'],'ab');self.assertFalse(d['segments'][0]['raw_literal_contiguous'])
    def test_paragraph_prefix(self):
        d=f('<%>ab.cd');self.assertFalse(d['segments'][0]['verbatim_between_boundaries']);self.assertTrue(d['segments'][1]['verbatim_between_boundaries'])
    def test_position_adjacent(self):
        d=f('a<@H=A>.b');self.assertTrue(d['segments'][0]['raw_literal_contiguous']);self.assertFalse(d['segments'][0]['verbatim_between_boundaries'])
    def test_internal_whitespace(self):
        d=f('a b.c');self.assertEqual(d['cleaned_text'],'ab.c');self.assertFalse(d['segments'][0]['raw_literal_contiguous'])
    def test_unicode_codepoint_offsets(self):
        d=f('א.ב');self.assertEqual(d['clean_character_origins'][2]['raw_start'],2);self.assertFalse(d['segments'][0]['is_plain_EVA'])
    def test_bracket_curly_punctuation(self):
        d=f('a.[b:c.d].{e,f}.g');self.assertEqual([s['text'] for s in d['segments']],['a','[b:c.d]','{e,f}','g'])
    def test_empty_segment(self):
        d=f('a..b');self.assertEqual(d['segments'][1]['text'],'');self.assertIsNone(d['segments'][1]['raw_envelope']);self.assertFalse(d['segments'][1]['is_plain_EVA'])
    def test_locus_edges(self):
        d=f('ab');self.assertFalse(d['segments'][0]['explicit_source_period_bounded']);self.assertTrue(d['segments'][0]['source_period_or_edge_bounded'])
    def test_uncertain_comma(self):self.assertEqual(f('a,b')['boundaries'][0]['source_kind'],'SOURCE_COMMA')
    def test_drawing_inside_curly(self):
        d=f('{a<~>b}');self.assertEqual(len(d['segments']),1);self.assertEqual(d['cleaned_text'],'{a.b}');self.assertFalse(d['segments'][0]['raw_literal_contiguous'])
    def test_malformed(self):
        for raw in ['a.[b','a}b','a<%b']:
            with self.assertRaises(ValueError):f(raw)
            with self.assertRaises(ValueError):text_view(raw)
    def test_unsupported_tag(self):
        with self.assertRaises(ValueError):f('a<foo>b')
    def test_complete_partition(self):
        d=f(' a.<$>b \t');self.assertEqual(''.join(p['raw_text'] for p in d['raw_pieces']),d['raw_text']);self.assertEqual(''.join(p['emitted'] for p in d['raw_pieces']),d['cleaned_text'])
    def test_empty_output(self):
        d=f(' \t<%>');self.assertEqual(d['cleaned_text'],'');self.assertEqual([s['text'] for s in d['segments']],['']);self.assertEqual(d['clean_character_origins'],[])
if __name__=='__main__':unittest.main()

