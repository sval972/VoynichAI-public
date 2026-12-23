import unittest
from fractions import Fraction
from src.statistics.two_sided_boundary import collect
from src.statistics.q_prefix_conditioning import measure

def line(i,left,right,page='f1r',group='f1',split='train',sta=False):
    tokens=[left,right,'z']; units=[list(w) for w in tokens]
    if sta:units=[['L','A2' if left.endswith('y') else 'X'],(['D1'] if right.startswith('q') else [])+['R'],['Z']]
    return i,dict(locus_id=page+'.'+str(i),page=page,folio_group=group,split=split,tokens=tokens,units=units)

class TwoSidedTests(unittest.TestCase):
    def test_pair_context_removes_pooled_composition(self):
        rows=[line(i,'ay','qb') for i in range(8)]+[line(20+i,'bx','b') for i in range(8)]
        s,_=collect(rows,'EVA');b=[x for x in s if x['context'][2]==('b',)]
        self.assertEqual(len(b),2);self.assertTrue(all(not x['variable'] for x in b))
        self.assertEqual(Fraction(measure(b)['likelihood_ratio_or2']['exact']),1)
    def test_true_within_pair_signal(self):
        rows=[]
        for left,right,n in [('ay','qb',3),('ay','b',1),('ax','qb',1),('ax','b',3)]:
            for _ in range(n):rows.append(line(len(rows),left,right))
        s,_=collect(rows,'EVA');b=[x for x in s if x['context'][2]==('b',)]
        self.assertEqual(len(b),1);self.assertTrue(b[0]['variable'])
        self.assertGreater(Fraction(measure(b)['likelihood_ratio_or2']['exact']),1)
    def test_empty_left_is_context_empty_right_is_excluded(self):
        s,e=collect([line(1,'y','b'),line(2,'x','q')],'EVA')
        self.assertEqual(e[0]['left_prefix'],());self.assertTrue(e[2]['excluded'])
        self.assertEqual(sum(x['n'] for x in s),3)
    def test_unit_roles_and_source_identities(self):
        s,e=collect([line(2,'ay','qb',sta=True)],'STA')
        self.assertTrue(e[0]['q'] and e[0]['y']);self.assertEqual(e[0]['left_prefix'],('L',))
        self.assertEqual([x['role'] for x in e],['SECOND','LAST'])
        self.assertEqual(e[0]['right_base'],('R',));self.assertEqual(e[0]['source_index'],2)
    def test_page_and_left_context_separate(self):
        s,_=collect([line(1,'ay','b'),line(2,'by','b'),line(3,'ay','b',page='f1v')],'EVA')
        self.assertEqual(len([x for x in s if x['context'][2]==('b',)]),3)
    def test_order_invariant_tables(self):
        rows=[line(1,'ay','b'),line(2,'ax','qb')]
        self.assertEqual(collect(rows,'EVA')[0],collect(list(reversed(rows)),'EVA')[0])
    def test_refuse_protected_duplicate_and_invalid(self):
        for rows,rep in [([line(1,'ay','b',split='validation')],'EVA'),([line(1,'ay','b')]*2,'EVA'),([line(1,'ay','b')],'OTHER')]:
            with self.assertRaises(ValueError):collect(rows,rep)
