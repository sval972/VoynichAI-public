import unittest,copy
from src.statistics.historical_alias_readiness import assess,reconstruct,overlap_witnesses

def row(sign='§',target='te',prefix='',suffix='',i=0,page='p0',status='accepted'):
    return dict(record_id=str(i),source_path='w/'+str(i),byte_start=i,byte_end=i+1,page_event_path=page,status=status,facs=prefix+sign+suffix,dipl=prefix+target+suffix,outside_chunks=[prefix,suffix],spans=[dict(facs=dict(text=sign),dipl=dict(text=target))])

def family(sign='§',target='te',n=100,offset=0):return [row(sign,target,chr(65+i%10),i=offset+i,page='p'+str(i%3)) for i in range(n)]

class HistoricalAliasTests(unittest.TestCase):
    def test_reconstruct(self):self.assertEqual(reconstruct(row(prefix='A',suffix='b')),('A§b','Ateb'))
    def test_wrong_reconstruction(self):
        r=row();r['dipl']='bad'
        with self.assertRaises(ValueError):reconstruct(r)
    def test_missing_chunk(self):
        r=row();r['outside_chunks']=[]
        with self.assertRaises(ValueError):reconstruct(r)
    def test_empty_marker(self):
        with self.assertRaises(ValueError):reconstruct(row(sign=''))
    def test_multicodepoint(self):self.assertIn('MULTI_CODEPOINT_SIGN',assess([row('n\u0304','nn')])['families'][0]['failed_conditions'])
    def test_ambiguous(self):self.assertIsNone(assess([row(i=1),row(target='ke',i=2)])['families'][0]['single_expansion'])
    def test_not_shortening(self):self.assertIn('NOT_SHORTENING',assess([row(target='t')])['families'][0]['failed_conditions'])
    def test_canonical_alias(self):self.assertIn('ALIAS_PRESENT_IN_EXPANDED_SOURCE',assess([row(target='§t')])['families'][0]['failed_conditions'])
    def test_unmarked_alias(self):self.assertIn('UNMARKED_OR_COMPOSITE_SURFACE_OCCURRENCES',assess([row(prefix='§')])['families'][0]['failed_conditions'])
    def test_wholeword(self):self.assertEqual(assess([row()])['families'][0]['whole_word_occurrences'],1)
    def test_single_family_supported(self):self.assertTrue(assess(family())['families'][0]['eligible'])
    def test_count_boundary(self):self.assertIn('FEWER_THAN_100_SPANS',assess(family(n=99))['families'][0]['failed_conditions'])
    def test_wordtype_boundary(self):self.assertIn('FEWER_THAN_10_CARRIER_WORD_TYPES',assess([row(i=i,page='p'+str(i%3)) for i in range(100)])['families'][0]['failed_conditions'])
    def test_missing_pages_not_counted(self):self.assertEqual(assess([row(page=None)])['families'][0]['page_events'],0)
    def test_safe_images(self):self.assertEqual(overlap_witnesses('te','ke'),[])
    def test_identical(self):self.assertEqual(overlap_witnesses('te','te')[0]['kind'],'IDENTICAL_IMAGE')
    def test_self_overlap(self):self.assertTrue(overlap_witnesses('aa','ke'))
    def test_cross_overlap(self):self.assertTrue(overlap_witnesses('te','ek'))
    def test_containment(self):self.assertTrue(overlap_witnesses('te','kte'))
    def test_pair_supported_but_corpus_small(self):
        s=assess(family()+family('¤','ke',offset=100));self.assertIsNotNone(s['chosen_pair']);self.assertFalse(s['joint_readiness_pass'])
    def test_original_exclusions(self):self.assertEqual(assess([row(status='excluded')])['record_decisions'][0]['excluded_reason'],'ORIGINAL_E013_EXCLUSION')
    def test_no_pair_explicit(self):self.assertEqual(assess(family())['record_decisions'][0]['excluded_reason'],'NO_QUALIFYING_PAIR')
    def test_private_use_preserved(self):self.assertEqual(assess([row('\ue000','te')])['families'][0]['codepoints'],['U+E000'])
    def test_no_mutation(self):
        r=family();old=copy.deepcopy(r);assess(r);self.assertEqual(r,old)

if __name__=='__main__':unittest.main()
