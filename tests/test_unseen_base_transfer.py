import unittest,copy
from src.statistics.unseen_base_transfer import classify,canonical,vocabularies,support,summarize

class NoveltyTests(unittest.TestCase):
    def test_complete_four_class_partition_and_known_priority(self):
        raw=frozenset([tuple('qb'),tuple('q')]);base=frozenset([tuple('b')])
        for word,expected in [('qb','KNOWN_SURFACE'),('q','KNOWN_SURFACE'),('qq','NEW_UNSUPPORTED'),('b','NEW_SURFACE_KNOWN_BASE'),('qc','NEW_BASE'),('c','NEW_BASE')]:
            self.assertEqual(classify(word,'q',raw,base)[0],expected)
    def test_canonical_exceptions_and_empty(self):
        self.assertIsNone(canonical('q','q'));self.assertIsNone(canonical('qqb','q'))
        self.assertEqual(canonical('qby','q'),tuple('by'))
        with self.assertRaises(ValueError):canonical([],'q')
    def test_union_across_roles_and_immutable_vocabulary(self):
        s=dict(raw=dict(words=[dict(role='LAST',entries=[[list('qb'),3]])]),base=dict(words=[dict(role='SECOND',entries=[[list('b'),2]])]))
        old=copy.deepcopy(s);raw,base=vocabularies(s)
        self.assertEqual(classify('b','q',raw,base)[0],'NEW_SURFACE_KNOWN_BASE')
        for _ in range(3):self.assertEqual(classify('c','q',raw,base)[0],'NEW_BASE')
        self.assertEqual(s,old);self.assertNotIn(tuple('c'),base)
    def test_unit_representation_is_not_decoded(self):
        self.assertEqual(classify(['D1','A1'],'D1',set(),{('A1',)})[0],'NEW_SURFACE_KNOWN_BASE')
        self.assertEqual(canonical(['q','A1'],'D1'),('q','A1'))
    def test_conservation_and_empty_class(self):
        rows=[]
        for g,category,p,n in [('f1','NEW_BASE','3/4',5),('f2','KNOWN_SURFACE','1/4',1)]:
            for _ in range(n):rows.append(dict(group=g,novelty=category,word=list('qb'),canonical_base=list('b'),previous_end='y',p={'RAW':'1/2','RAW_QY':p}))
        s=summarize(rows,'y','q')
        self.assertAlmostEqual(sum(c['equal_group_contribution'] for c in s['classes']),s['all_targets']['equal_group'])
        self.assertAlmostEqual(sum(c['token_contribution'] for c in s['classes']),s['all_targets']['pooled'])
        self.assertIsNone(s['classes'][1]['gain']);self.assertEqual(s,summarize(rows,'y','q'))
    def test_support_counts_physical_groups(self):
        rows=[dict(group='f1',novelty='NEW_BASE')]*100
        self.assertFalse(support(rows)['ready'])
        rows=[dict(group='f'+str(i%10),novelty='NEW_BASE') for i in range(100)]
        self.assertTrue(support(rows)['ready'])
