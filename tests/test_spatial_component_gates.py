"""Source-free decision examples: intended rule and deliberately failed alternatives."""
import copy,unittest
from src.corpus.spatial_components import measure,evaluate

def fixture(dot_tops=(4,8,16,26),row5_dot=False):
    rows=[];measured=[]
    for i in range(5):
        gray=[[255]*20 for _ in range(32)]
        for y in range(4,24):
            for x in range(4,8):gray[y][x]=0
        if i<4 or row5_dot:
            top=dot_tops[i] if i<4 else 10
            for y in range(top,top+2):
                for x in (10,11):gray[y][x]=0
        row=dict(row=i+1,crop=[100,200,120,232],body_hint=[104,204,108,224],
                 modifier_hint=[110,200+dot_tops[i],112,202+dot_tops[i]] if i<4 else None)
        rows.append(row);measured.append(measure(gray,128))
    return rows,measured

class SpatialGateTests(unittest.TestCase):
    def test_all_fixed_requirements_positive(self):
        rows,m=fixture();r=evaluate(rows,m)
        self.assertTrue(r['pass_all']);self.assertTrue(r['strict_vertical_order'])
        self.assertGreater(r['rows'][3]['relative_xy'][1],1)
    def test_equal_vertical_positions_fail(self):
        rows,m=fixture((4,4,16,26));self.assertFalse(evaluate(rows,m)['pass_all'])
    def test_reversed_vertical_positions_fail(self):
        rows,m=fixture((8,4,16,26));r=evaluate(rows,m)
        self.assertTrue(all(v['pass_row'] for v in r['rows']));self.assertFalse(r['strict_vertical_order'])
    def test_negative_row_extra_dot_fails(self):
        rows,m=fixture(row5_dot=True);r=evaluate(rows,m)
        self.assertFalse(r['pass_all']);self.assertIn('CANDIDATE_COUNT',r['rows'][4]['failures'])
    def test_hints_only_affect_evaluation_not_measurement(self):
        rows,m=fixture();unchanged=copy.deepcopy(m)
        rows[0]['modifier_hint']=[0,0,1,1]
        r=evaluate(rows,m);self.assertIn('MODIFIER_HINT_CONTAINMENT',r['rows'][0]['failures'])
        self.assertEqual(m,unchanged)
    def test_bad_body_hint_fails(self):
        rows,m=fixture();rows[1]['body_hint']=[0,0,1,1]
        self.assertIn('BODY_HINT_IOU',evaluate(rows,m)['rows'][1]['failures'])
    def test_body_height_gate_separate_from_component_presence(self):
        rows,m=fixture();m[0]['body_height_ready']=False
        self.assertIn('BODY_HEIGHT',evaluate(rows,m)['rows'][0]['failures'])
    def test_reordered_rows_refused(self):
        rows,m=fixture();rows[0],rows[1]=rows[1],rows[0]
        with self.assertRaises(ValueError):evaluate(rows,m)

if __name__=='__main__':unittest.main()
