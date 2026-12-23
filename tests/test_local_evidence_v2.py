import unittest
import test_local_evidence as _base
from src.corpus.ivtff_origin_ledger import origin_ledger
from src.corpus.local_evidence_v2 import describe_local
class Tests(_base.Tests):
    def f(self,raw,old=False,**kw):
        r=dict(source_id='ZL',split='train',alphabet='Eva-',locus_type='P0',invalid_locus=False,line_analysis_exclusions=[],flags=[]);r.update(kw);return describe_local(r,origin_ledger(raw),old)
    def test_it_evat_supported(self):self.assertTrue(self.f('a.b.c',source_id='IT',alphabet='EvaT')['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_cross_witness_alphabet_blocked(self):self.assertFalse(self.f('a.b.c',source_id='IT',alphabet='Eva-')['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
    def test_unknown_source_blocked(self):self.assertFalse(self.f('a.b.c',source_id='OTHER')['segments'][1]['CONSERVATIVE_P0P1_LOCAL'])
if __name__=='__main__':unittest.main()
