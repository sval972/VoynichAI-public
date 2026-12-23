import unittest,itertools
from src.statistics.deletion_conflict_core import shrink_conflict

class DeletionCoreTests(unittest.TestCase):
    def run_core(self,conflicts,order=(0,1,2),unknown=()):
        def decide(ids):return dict(status='UNKNOWN_CENSORED' if tuple(ids) in unknown else 'IMPOSSIBLE' if any(set(c)<=set(ids) for c in conflicts) else 'POSSIBLE')
        return shrink_conflict([0,1,2],order,decide,'fixture_negative')
    def test_pair(self):self.assertEqual(self.run_core([(0,1)])['core_group_indices'],[0,1])
    def test_order_matters(self):self.assertNotEqual(self.run_core([(0,1),(1,2)])['core_group_indices'],self.run_core([(0,1),(1,2)],order=(2,1,0))['core_group_indices'])
    def test_unknown_kept(self):
        r=self.run_core([(0,1)],unknown=((0,1),));self.assertEqual(r['core_group_indices'],[0,1,2]);self.assertEqual(r['irreducibility'],'UNRESOLVED_DELETIONS')
    def test_bad_order(self):
        with self.assertRaises(ValueError):self.run_core([(0,1)],order=(0,1,1))
    def test_premise_required(self):
        with self.assertRaises(ValueError):shrink_conflict([0],[0],lambda ids:dict(status='POSSIBLE'),'')
    def test_all_monotone_three_group_conflicts(self):
        functions=0;orders=0
        for bits in range(256):
            f=[bool(bits>>m&1) for m in range(8)]
            if f[0] or not f[7] or any(f[a] and not f[b] for a in range(8) for b in range(8) if a&b==a):continue
            functions+=1
            for order in itertools.permutations(range(3)):
                r=shrink_conflict([0,1,2],order,lambda ids:dict(status='IMPOSSIBLE' if f[sum(1<<i for i in ids)] else 'POSSIBLE'),'exhaustive_monotone_negative');core=r['core_group_indices'];self.assertTrue(f[sum(1<<i for i in core)]);self.assertTrue(all(not f[sum(1<<i for i in core if i!=g)] for g in core));self.assertEqual(r['irreducibility'],'DELETION_IRREDUCIBLE');orders+=1
        self.assertEqual((functions,orders),(18,108))

if __name__=='__main__':unittest.main()
