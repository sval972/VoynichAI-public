import unittest
from src.corpus.ivtff_origin_ledger import origin_ledger
from src.corpus.local_evidence import describe_local
class Tests(unittest.TestCase):
    def f(self,raw,old=False,**kw):
        r=dict(split='train',alphabet='Eva-',locus_type='P0',invalid_locus=False,line_analysis_exclusions=[],flags=[]);r.update(kw);return describe_local(r,origin_ledger(raw),old)
    def test_plain_interior(self):self.assertTrue(self.f('a.b.c')['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_edges_separate(self):
        s=self.f('a.b.c')['segments'][0];self.assertFalse(s['RAW_DOT_INTERIOR']);self.assertTrue(s['CONSERVATIVE_P0P1_EDGE_SENSITIVITY'])
    def test_uncertain(self):self.assertFalse(self.f('a,b.c')['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_drawing(self):self.assertFalse(self.f('a<->b.c')['segments'][1]['RAW_DOT_INTERIOR'])
    def test_adjacent_metadata(self):self.assertFalse(self.f('a.b<%>.c')['segments'][1]['RAW_DOT_INTERIOR'])
    def test_internal_space(self):self.assertFalse(self.f('a.b c.d')['segments'][1]['RAW_DOT_INTERIOR'])
    def test_ligature_elsewhere(self):self.assertTrue(self.f('{a}.b.c',flags=['ligature'])['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_global_blockers(self):
        for flag in ('linked_fragment','truncated','drawing_interruption'):
            d=self.f('a.b.c',line_analysis_exclusions=[flag]);self.assertTrue(d['segments'][1]['RAW_DOT_INTERIOR']);self.assertFalse(d['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_metadata_blockers(self):
        for kw in [dict(alphabet='Other'),dict(locus_type='L0'),dict(invalid_locus=True)]:self.assertFalse(self.f('a.b.c',**kw)['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_old_unchanged(self):
        s=self.f('a.b<%>.c',old=True)['segments'][1];self.assertTrue(s['OLD_STRICT_INTERIOR']);self.assertFalse(s['CONSERVATIVE_P0P1_LOCAL'])
    def test_empty(self):self.assertFalse(self.f('a..b')['segments'][1]['RAW_DOT_INTERIOR'])
    def test_protected(self):
        with self.assertRaises(ValueError):self.f('a.b.c',split='validation')
if __name__=='__main__':unittest.main()
