import unittest,copy
from src.statistics.space_pressure_selection import select
from tools.audit_E1119_selection import expected
def fixture():
    records=[]
    for locus,word,last in [('f1r.1','dam',True),('f1r.2','dam',True),('f1r.3','daiin',False),('f1r.4','daiin',False)]:
        words=[list('a'),list('y'),list(word)] if last else [list(word),list('a'),list('y')]
        units=[['X','B3'] if ''.join(w)=='dam' else (['X','G1'] if ''.join(w)=='daiin' else ['A']) for w in words]
        for witness in ('ZL','IT'):
            records.append((len(records),dict(locus_id=locus,page='f1r',folio_group='f1',split='train',view=witness+'|strict-v1',tokens=copy.deepcopy(words),units=copy.deepcopy(units))))
    split={'f1':dict(split='train',pages=['f1r','f1v'])}
    manifest=dict(canvases=[dict(label={'none':['1r']},canvas_id='canvas',width=100,height=200,images=[dict(id='https://example.invalid/image.jpg',format='image/jpeg')])])
    return copy.deepcopy((records,split,manifest))
class SelectionTests(unittest.TestCase):
    def test_complete_selection_and_oracle(self):
        args=fixture();s=select(*args);self.assertEqual(s,expected(*args));self.assertEqual(s['candidate_pairs'],4);self.assertEqual(s['history_candidates'],['f1r']);self.assertEqual(len(s['pages'][0]['selected_pairs']),2)
    def test_witness_disagreement(self):
        records,split,manifest=fixture();records[1][1]['tokens']=[list('x')]*3
        s=select(records,split,manifest);self.assertEqual(s['counts']['token_disagreement_loci'],1);self.assertEqual(s['target_occurrences'],1);self.assertEqual(s['history_candidates'],[])
    def test_split_and_page_isolation(self):
        records,split,manifest=fixture();records[0][1]['split']='val'
        with self.assertRaises(ValueError):select(records,split,manifest)
        records,split,manifest=fixture();records[0][1]['page']='f2r'
        with self.assertRaises(ValueError):select(records,split,manifest)
    def test_terminal_and_empty_base(self):
        records,split,manifest=fixture()
        for _,r in records:
            if r['locus_id']=='f1r.1':r['tokens']=[list('dam'),list('a'),list('y')];r['units']=[['X','B3'],['A'],['A']]
            if r['locus_id']=='f1r.2':r['tokens'][-1]=['m'];r['units'][-1]=['B3']
        self.assertEqual(select(records,split,manifest)['target_occurrences'],0)
    def test_unit_compatibility_both_witnesses(self):
        records,split,manifest=fixture()
        for _,r in records:
            if r['view'].startswith('IT') and r['locus_id'] in ('f1r.3','f1r.4'):r['units'][0]=['DIFFERENT','G1']
        self.assertEqual(select(records,split,manifest)['candidate_pairs'],0)
    def test_no_counterpart_reuse(self):
        records,split,manifest=fixture();records=[x for x in records if x[1]['locus_id']!='f1r.4']
        s=select(records,split,manifest);self.assertEqual(s['candidate_pairs'],2);self.assertEqual(len(s['pages'][0]['selected_pairs']),1);self.assertFalse(s['pages'][0]['ready'])
    def test_units_matched_within_separate_witnesses(self):
        records,split,manifest=fixture()
        for _,r in records:
            if r['view'].startswith('IT'):
                i=2 if r['locus_id'] in ('f1r.1','f1r.2') else 0;r['units'][i][0]='IT_PREFIX'
        self.assertEqual(select(records,split,manifest)['candidate_pairs'],4)
    def test_deterministic_input_order_and_ordinary_mapping(self):
        args=fixture();s=select(*args);self.assertEqual(s,select(list(reversed(args[0])),*args[1:]))
        args[2]['canvases'].append(copy.deepcopy(args[2]['canvases'][0]));self.assertEqual(select(*args)['history_candidates'],[])
if __name__=='__main__':unittest.main()
