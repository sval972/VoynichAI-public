import unittest
from copy import deepcopy
from src.statistics.short_token_contexts import position,selected_records,summarize,pair_contexts

def row(view='a',tokens=None,**kw):
    ts=['x','ab','y'] if tokens is None else tokens
    r=dict(view=view,locus_id='L1',page='f1r',folio_group='f1',split='train',
        tokens=ts,units=[['U'] for _ in ts],spans=[[{'start':0,'end':len(t),'code':'U'}] for t in ts],
        paragraph_start=False,paragraph_end=True,locus_type='P0',locator='@',
        source_line_start=1,source_line_end=1,source_sha256='hash')
    r.update(kw);return r
S={'f1':{'split':'train','pages':['f1r']}}

class Tests(unittest.TestCase):
    def test_positions(self):
        self.assertEqual([position(i,3) for i in range(3)],['first','interior','last'])
        self.assertEqual(position(0,1),'only')
    def test_invalid_positions(self):
        for args in [(0,0),(-1,2),(2,2),(True,1)]:
            with self.assertRaises(ValueError):position(*args)
    def test_filter_before_tokens(self):
        r=selected_records([{'view':'protected','split':'test'},{'view':'a','split':'validation'},row()],['a'],S)
        self.assertEqual(list(r['a']),['L1'])
    def test_membership(self):
        with self.assertRaises(ValueError):selected_records([row(page='f2r')],['a'],S)
    def test_empty(self):
        for ts in [[],['']]:
            with self.assertRaises(ValueError):selected_records([row(tokens=ts)],['a'],S)
    def test_duplicate(self):
        with self.assertRaises(ValueError):selected_records([row(),row()],['a'],S)
    def test_denominators_roles_flags(self):
        r=selected_records([row(),row(tokens=['z'],locus_id='L2',locus_type='L0')],['a'],S)
        occ,s=summarize(r);a=s['a'];self.assertEqual(a['tokens'],4);self.assertEqual(a['short_occurrences'],3)
        self.assertEqual(a['opportunities_by_role'],[{'locus_type':'L0','all_tokens':1,'short_tokens':1},{'locus_type':'P0','all_tokens':3,'short_tokens':2}])
        self.assertEqual(a['types'][0]['paragraph_start_counts'],{'flagged_true':0,'unmarked_unknown':1})
        self.assertEqual(a['types'][0]['P0_occurrence_pointers'],[['L1',0]])
        self.assertEqual(occ[0]['token_spans'],row()['spans'][0])
    def test_exact_pair(self):
        out=pair_contexts(selected_records([row('a'),row('b')],['a','b'],S),['a','b'])
        self.assertEqual(len(out),2);self.assertTrue(all(r['status']=='CORROBORATED_FULL_LOCUS' for r in out))
    def test_same_short_different_whole(self):
        out=pair_contexts(selected_records([row('a'),row('b',tokens=['x','cd','y'])],['a','b'],S),['a','b'])
        self.assertTrue(all('full_token_lists_differ' in r['reasons'] for r in out))
    def test_missing_position(self):
        out=pair_contexts(selected_records([row('a'),row('b',tokens=['ab'])],['a','b'],S),['a','b'])
        self.assertIn('right_position_missing',out[1]['reasons']);self.assertIsNone(out[1]['right'])
    def test_missing_locus(self):
        out=pair_contexts(selected_records([row('a')],['a','b'],S),['a','b'])
        self.assertTrue(all('right_locus_missing' in r['reasons'] for r in out))
    def test_metadata_difference(self):
        out=pair_contexts(selected_records([row('a'),row('b',locator='+',locus_type='L0')],['a','b'],S),['a','b'])
        self.assertTrue(all(set(r['reasons'])=={'locator_differs','locus_type_differs'} for r in out))
    def test_literal_mismatch(self):
        out=pair_contexts(selected_records([row('a'),row('b',tokens=['z','ab','y'])],['a','b'],S),['a','b'])
        self.assertIn('literal_at_position_differs',out[0]['reasons'])
    def test_formal_alignment(self):
        with self.assertRaises(ValueError):selected_records([row(units=[])],['a'],S)
if __name__=='__main__':unittest.main()

