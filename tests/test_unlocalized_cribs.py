import unittest,copy
from src.statistics.unlocalized_cribs import solve_crib_associations as solve

def req(rows,forms,distinct=False):return dict(alphabet=list('ABCD'),rows=[dict(id='r'+str(i),units=list(s)) for i,s in enumerate(rows)],clues=[dict(id='c'+str(i),forms=w,allowed_placements=None) for i,w in enumerate(forms)],distinct_rows=distinct)
class CribTests(unittest.TestCase):
    def test_exact(self):
        q=req(['xyx'],[['ABA']]);r=solve(q);self.assertEqual(r['partial_keys'][0]['mapping'],{'x':'A','y':'B'})
    def test_equality(self):self.assertEqual(solve(req(['xxy'],[['ABA']]))['key_statement'],'NO_COMPATIBLE_COMPLETION')
    def test_injectivity(self):self.assertEqual(solve(req(['xy'],[['AA']]))['found_partial_maps'],0)
    def test_wrong_same_pattern(self):self.assertEqual(solve(req(['xyxy'],[['ABAB','CDCD']]))['found_partial_maps'],2)
    def test_shared_conflict(self):
        q=req(['xyx','xzx'],[['ABA'],['BCB']],True)
        for i,c in enumerate(q['clues']):c['allowed_placements']=[dict(row_id='r'+str(i),start=0)]
        self.assertEqual(solve(q)['found_partial_maps'],0)
    def test_unknown_row(self):self.assertEqual(solve(req(['xyx','xzx'],[['ABA'],['ACA']],True))['found_partial_maps'],2)
    def test_known_row(self):
        q=req(['xyx','xzx'],[['ABA'],['ACA']],True);q['clues'][0]['allowed_placements']=[dict(row_id='r0',start=0)];self.assertEqual(solve(q)['found_partial_maps'],1)
    def test_duplicate_forms(self):
        r=solve(req(['xy'],[['AB','AB']]));self.assertEqual((r['found_partial_maps'],r['found_assignment_count']),(1,2))
    def test_distinct_rows(self):self.assertEqual(solve(req(['xy'],[['A'],['B']],True))['found_partial_maps'],0)
    def test_shared_row_allowed(self):self.assertEqual(solve(req(['xy'],[['A'],['B']]))['found_partial_maps'],2)
    def test_no_padding(self):
        q=req(['xyx','zw'],[['ABA']]);q['clues'][0]['allowed_placements']=[dict(row_id='r0',start=0)];r=solve(q);self.assertEqual(set(r['partial_keys'][0]['mapping']),{'x','y'})
    def test_censor_zero(self):
        r=solve(req(['xyx'],[['ABA']]),0);self.assertEqual((r['status'],r['key_statement'],len(r['frontier'])),('CENSORED_NODE_LIMIT','UNRESOLVED',1))
    def test_empty_placements(self):
        q=req(['xyx'],[['ABA']]);q['clues'][0]['allowed_placements']=[];self.assertEqual(solve(q)['found_partial_maps'],0)
    def test_unsupported(self):
        with self.assertRaises(ValueError):solve(req(['x'],[['Z']]))
    def test_bad_cap(self):
        with self.assertRaises(ValueError):solve(req(['x'],[['A']]),-1)
    def test_no_mutation(self):
        q=req(['xyx'],[['ABA']]);old=copy.deepcopy(q);solve(q);self.assertEqual(q,old)
