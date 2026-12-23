import unittest
from src.statistics.q_physical_panel import panel

def event(i,y=False,q=False,**overrides):
    r=dict(group='f108',page='f108r',locus='f108r.'+str(i),index=2,
           role='INTERIOR',base=list('okedy'),excluded=False,y=y,q=q)
    r.update(overrides)
    return r

class PanelTests(unittest.TestCase):
    def test_four_cells_and_permutation(self):
        rows=[event(i,bool(i//2),bool(i%2)) for i in range(4)]
        a=panel(rows); self.assertEqual(a,panel(list(reversed(rows))))
        self.assertEqual(len({c['event']['locus'] for c in a['cases']}),4)
    def test_hash_rank_not_input_or_occurrence_order(self):
        rows=[event(i) for i in range(20)]
        p=panel(rows)
        self.assertEqual(p['cases'][0]['event'],min(p['frame'],key=lambda x:x['rank']))
    def test_empty_cell_preserved(self):
        self.assertIsNone(panel([event(1)])['cases'][1]['event'])
    def test_exact_scope_filter(self):
        rows=[event(1),event(2,page='f108v'),event(3,base=list('okeedy')),
              event(4,role='LAST'),event(5,excluded=True)]
        self.assertEqual(len(panel(rows)['frame']),1)
    def test_group_isolation(self):
        with self.assertRaises(ValueError):panel([event(1,group='f57')])
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError):panel([event(1),event(1)])
    def test_nonboolean_rejected(self):
        with self.assertRaises(ValueError):panel([event(1,y=1)])
