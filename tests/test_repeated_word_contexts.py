import unittest
from copy import deepcopy
from src.statistics.repeated_word_contexts import context_slot as c,target_occurrences as select

def record(view='a|strict-v1',tokens=None,**kw):
    r=dict(view=view,locus_id='f1r.1',tokens=['aa','bb','cc'] if tokens is None else tokens,
        page='f1r',folio_group='f1',split='train',locus_type='P0',locator='@',
        source_sha256='h',source_line_start=1,source_line_end=1,paragraph_start=False,paragraph_end=False)
    r.update(kw);return r
def src(**kw):
    r=record();r.pop('view');r.update(source_id='a',segments=['aa','bb','cc'],boundaries=['uncertain','certain']);r.update(kw);return r
def elig(ok=True):return dict(eligible=ok,reasons=[] if ok else ['uncertain_space'])
S={'f1':{'split':'train','pages':['f1r']}}
class Tests(unittest.TestCase):
    def test_all_occurrences(self):
        r=record(tokens=['aa','aa','cc']);self.assertEqual([i for x,i in select([r],{'a|strict-v1':{'aa'}},S)],[0,1])
    def test_filter_before_tokens(self):
        self.assertEqual(select([{'view':'protected','split':'test'}],{'a|strict-v1':{'aa'}},S),[])
    def test_full(self):self.assertEqual(c(record(),0,'a|strict-v1',record(),elig(),src())['status'],'FULL_LOCUS_MATCH')
    def test_same_token_other_context(self):
        self.assertEqual(c(record(),0,'a|strict-v1',record(tokens=['aa','xx','cc']),elig(),src())['status'],'TOKEN_AGREEMENT_DIFFERENT_CONTEXT')
    def test_source_missing(self):self.assertEqual(c(record(),0,'b|strict-v1',None,None,None)['status'],'SOURCE_LOCUS_MISSING')
    def test_ineligible_unknown(self):
        r=c(record(),0,'a|strict-v1',None,elig(False),src());self.assertIsNone(r['target_positions']);self.assertEqual(r['eligibility']['reasons'],['uncertain_space'])
    def test_gaps_preserved(self):
        a=c(record(),0,'a|strict-v1',None,elig(False),src())
        b=c(record(),0,'a|uncertain-join-v1',record(view='a|uncertain-join-v1',tokens=['aabb','cc']),elig(),src())
        self.assertEqual(a['processed_source_row']['boundaries'],b['processed_source_row']['boundaries'])
        self.assertEqual(b['record']['tokens'],['aabb','cc'])
    def test_paragraph_flags_not_semantics(self):
        r=c(record(),0,'a|strict-v1',record(),elig(),src());self.assertFalse(r['record']['paragraph_start'])
    def test_missing_position(self):
        self.assertEqual(c(record(),2,'a|strict-v1',record(tokens=['aa']),elig(),src())['status'],'POSITION_MISSING')
    def test_different_token(self):
        self.assertEqual(c(record(),0,'a|strict-v1',record(tokens=['x','bb','cc']),elig(),src())['status'],'DIFFERENT_TOKEN')
    def test_wrong_group(self):
        with self.assertRaises(ValueError):select([record(page='f2r')],{'a|strict-v1':{'aa'}},S)
    def test_duplicate(self):
        with self.assertRaises(ValueError):select([record(),record()],{'a|strict-v1':{'aa'}},S)
if __name__=='__main__':unittest.main()

