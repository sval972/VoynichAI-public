import unittest,copy
from src.corpus.whitespace_word_runs import word_runs,source_window_origin
from src.statistics.boundary_window_features import feature_keys,feature_matches,window_denominators,matching_windows
from src.statistics.nullable_copy_shapes import nullable_parameters

def spans(items):
    result=[];offset=0
    for i,(kind,text) in enumerate(items):
        n=len(text.encode('utf8'));result.append(dict(index=i,kind=kind,text=text,start_byte=offset,end_byte=offset+n,flags=[]));offset+=n
    return result
def run(items):return list(word_runs(spans(items)))
W='WORD';O='OTHER'
class Tests(unittest.TestCase):
    def test_space(self):self.assertEqual(run([(W,'ab'),(O,' '),(W,'cd')])[0]['joined_text'],'abcd')
    def test_tab(self):self.assertEqual(len(run([(W,'a'),(O,'\t '),(W,'b')])),1)
    def test_newline_break(self):self.assertEqual(len(run([(W,'a'),(O,'\n'),(W,'b')])),2)
    def test_punctuation_break(self):self.assertEqual(len(run([(W,'a'),(O,', '),(W,'b')])),2)
    def test_structure_break(self):self.assertEqual(len(run([(W,'a'),('STRUCTURAL_CONTINUATION','~~'),(W,'b')])),2)
    def test_number_break(self):self.assertEqual(len(run([(W,'a'),('NUMBER','1'),(W,'b')])),2)
    def test_adjacent_not_merged(self):self.assertEqual(len(run([(W,'a'),(W,'b')])),2)
    def test_empty_gap_not_joined(self):self.assertEqual(len(run([(W,'a'),(O,''),(W,'b')])),2)
    def test_header_not_word(self):self.assertEqual(run([('SOURCE_HEADER','Title\n'),(W,'ab')])[0]['joined_text'],'ab')
    def test_no_word(self):self.assertEqual(run([(O,' \n')]),[])
    def test_leading_trailing_gap(self):self.assertEqual(run([(O,' '),(W,'ab'),(O,' ')])[0]['joined_text'],'ab')
    def test_utf8_origins(self):
        r=run([(W,'αβ'),(O,' '),(W,'γδ')])[0];o=source_window_origin(r,1,3);self.assertEqual([p['source_byte_interval'] for p in o['pieces']],[[2,4],[5,7]]);self.assertEqual(o['crossed_gap_span_indices'],[1])
    def test_whole(self):self.assertEqual(source_window_origin(run([(W,'ab')])[0],0,2)['stratum'],'WHOLE_WORD')
    def test_fragment(self):self.assertEqual(source_window_origin(run([(W,'abc')])[0],0,2)['stratum'],'INTRA_WORD_FRAGMENT')
    def test_cross(self):self.assertEqual(source_window_origin(run([(W,'ab'),(O,' '),(W,'cd')])[0],1,3)['stratum'],'WHITESPACE_CROSSING')
    def test_multiple_gaps(self):self.assertEqual(len(source_window_origin(run([(W,'a'),(O,' '),(W,'b'),(O,'\t'),(W,'c')])[0],0,3)['crossed_gaps']),2)
    def test_denominators(self):self.assertEqual(window_denominators(run([(W,'ab'),(O,' '),(W,'cd')])[0],2),dict(WHOLE_WORD=2,INTRA_WORD_FRAGMENT=0,WHITESPACE_CROSSING=1))
    def test_power(self):self.assertTrue(feature_matches('abab',('POWER',2,2,0)))
    def test_power_false(self):self.assertFalse(feature_matches('abac',('POWER',2,2,0)))
    def test_carry(self):self.assertTrue(feature_matches('فتتت',('CARRY',2,2,1)))
    def test_homogeneous(self):self.assertTrue(feature_matches('λλλ',('HOMOGENEOUS',3,1,0)))
    def test_homogeneous_false(self):self.assertFalse(feature_matches('λλβ',('HOMOGENEOUS',3,1,0)))
    def test_allnull_features(self):self.assertEqual(feature_keys(nullable_parameters('ab',2,{'a':'NULL','b':'NULL'},1)),[])
    def test_duplicates_preserved(self):self.assertEqual(len(list(matching_windows(run([(W,'aaaa')])[0],[('POWER',2,1,0)]))),3)
    def test_immutability(self):
        s=spans([(W,'a'),(O,' '),(W,'b')]);old=copy.deepcopy(s);list(word_runs(s));self.assertEqual(s,old)
