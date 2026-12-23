import unittest
from copy import deepcopy
from src.statistics.end_rewrite_forecast import decompose,fit,predict,choose,features
def record(identifier,source='abcd',target='abce',group='g1',context='CHAR:x'):
    return dict(pair_id=identifier,input=source,target=target,group_id=group,role='PRIOR_TRAIN',prefix_context='START',suffix_context=context)
def pair(identifier,index=0,status='COMPLETE_UNFLAGGED',text='abcd',target='abce',agreement='EXACT_SOURCE_LAYER_AGREEMENT'):
    return dict(pair_id=identifier,case=0,block_ordinal=0,surface_index=index,status=status,role='PRIOR_TRAIN',group_id='g',child_unsandhied_values=[text],parent_FORM=target,source_layer_agreement=agreement)
class EndRewriteForecastTests(unittest.TestCase):
    def test_unique(self):self.assertEqual(decompose('abcd','abce')['candidates'],[dict(prefix='a',suffix='e',core_start=1)])
    def test_ambiguous(self):self.assertEqual(decompose('aaa','aaaa')['status'],'AMBIGUOUS_DECOMPOSITION')
    def test_absent(self):self.assertEqual(decompose('abcd','axyd')['status'],'NO_DECOMPOSITION')
    def test_short(self):self.assertEqual(decompose('ab','ab')['status'],'SHORT_INPUT')
    def test_empty_emission(self):self.assertEqual(decompose('abcd','bc')['candidates'][0]['suffix'],'')
    def test_insertion_emission(self):self.assertEqual(decompose('abcd','zzbcqq')['candidates'][0]['prefix'],'zz')
    def test_identity_tie(self):self.assertEqual(choose([dict(output='e',count=1),dict(output='d',count=1)],'d'),'d')
    def test_length_unicode_tie(self):self.assertEqual(choose([dict(output='aa',count=1),dict(output='b',count=1),dict(output='a',count=1)],'x'),'a')
    def test_context_threshold(self):
        training=[record('1',target='abce'),record('2',target='abcd',context='OTHER'),record('3',target='abcd',context='OTHER')];f=fit(training,'held')
        self.assertEqual(predict('abcd','START','CHAR:x',f,'END_CONTEXT')['output'],'abcd')
        f=fit(training+[record('4',target='abce')],'held');self.assertEqual(predict('abcd','START','CHAR:x',f,'END_CONTEXT')['output'],'abce')
    def test_no_global_cell(self):self.assertEqual(predict('xyz','UNKNOWN','UNKNOWN',fit([],'h'),'END_CONTEXT')['output'],'xyz')
    def test_short_predict(self):self.assertEqual(predict('ab','START','END',fit([],'h'),'END_GLOBAL')['reason'],'SHORT_INPUT')
    def test_group_exclusion(self):
        with self.assertRaises(ValueError):fit([record('1',group='held')],'held')
    def test_protected(self):
        r=record('1');r['role']='PRIOR_VAL'
        with self.assertRaises(ValueError):fit([r],'held')
    def test_context_neighbors(self):
        r=features([pair('a'),pair('b',1,text='xyza')]);self.assertEqual(r[0]['prefix_context'],'START');self.assertEqual(r[0]['suffix_context'],'CHAR:x');self.assertEqual(r[1]['suffix_context'],'END')
    def test_flagged_neighbor_unknown(self):self.assertEqual(features([pair('a'),pair('b',1,status='COMPLETE_RECONSTRUCTION_KEY_PRESENT')])[0]['suffix_context'],'UNKNOWN')
    def test_layer_difference_no_bridge(self):
        r=features([pair('a',agreement='SOURCE_LAYER_DIFFERENCE')])[0];self.assertEqual((r['prefix_context'],r['suffix_context']),('UNKNOWN','UNKNOWN'))
    def test_input_immutable(self):
        training=[record('1')];old=deepcopy(training);f=fit(training,'h');predict('abcd','START','END',f,'END_CONTEXT');self.assertEqual(training,old)
    def test_protected_context(self):
        p=pair('x');p['role']='PRIOR_FINAL'
        with self.assertRaises(ValueError):features([p])
if __name__=='__main__':unittest.main()
