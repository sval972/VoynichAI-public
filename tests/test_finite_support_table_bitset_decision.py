import unittest,itertools,random
from src.statistics.finite_support_table_bitset_decision import _fully_bound_rows,decide_tables
from src.statistics.finite_support_table_decision import decide_tables as original

class BoundRowMaskTests(unittest.TestCase):
    def test_all_small_incidence_sets(self):
        upos={u:u for u in range(3)};rows=list(range(8));count=0
        for present in range(256):
            selected=[r for r in rows if present&(1<<r)];inc={u:sum(1<<i for i,r in enumerate(selected) if r&(1<<u)) for u in upos}
            for assigned in range(8):
                for compatible in [0,(1<<len(selected))-1,sum(1<<i for i in range(len(selected)) if i%2)]:
                    expected=sum(1<<i for i,r in enumerate(selected) if compatible&(1<<i) and not r&~assigned);self.assertEqual(_fully_bound_rows(compatible,inc,assigned,upos),expected);count+=1
        self.assertEqual(count,6144)
    def test_large_masks(self):
        rng=random.Random(627);upos={u:u for u in range(37)};rows=[rng.getrandbits(37) for _ in range(5000)];inc={u:sum(1<<i for i,r in enumerate(rows) if r&(1<<u)) for u in upos}
        for j in range(100):
            assigned=rng.getrandbits(37);compatible=rng.getrandbits(5000);expected=sum(1<<i for i,r in enumerate(rows) if compatible&(1<<i) and not r&~assigned);self.assertEqual(_fully_bound_rows(compatible,inc,assigned,upos),expected)
    def test_literal_trajectory(self):
        s=dict(unit_inventory=[2,7,11],atom_alphabet=['a','b'],groups=[[[[2,'a']],[[7,'b']]],[[[2,'b'],[11,'aa']],[[7,'a']]]]);a=decide_tables(**s);b=original(**s)
        for k in ['status','witness','nodes','states','original_domain']:self.assertEqual(a[k],b[k])
    def test_unknown_cap(self):
        r=decide_tables([0,1],['a','b'],[[[[0,'a']]],[[[1,'b']]]],max_nodes=1);self.assertEqual(r['status'],'UNKNOWN_CENSORED')
    def test_original_capacity(self):
        r=decide_tables(list(range(37)),[chr(0xe000+i) for i in range(242)],[[[[0,chr(0xe000)]]]])
        self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['original_domain'],58806)

if __name__=='__main__':unittest.main()
