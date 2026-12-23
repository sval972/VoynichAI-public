import unittest

from tools import E1328 as s


def row(i,page,locus,group='f1',fold=0):
    return dict(source_index=i,page=page,locus=locus,group=group,fold=fold,line='ab a a',K=3)


class FixedCountReplacementTests(unittest.TestCase):
    def test_replace_within_face_and_preserve_all_quotas(self):
        shared = [row(1,'f1r','a'),row(2,'f1r','b'),row(3,'f1v','c')]
        extra = [row(4,'f1r','d'),row(5,'f1r','e'),row(6,'f1r','f'),
                 row(7,'f2r','g','f2',1)]
        own = shared+extra
        left,original = s.select(shared,own,False)
        right,audit = s.select(shared[::-1],own[::-1],True)
        self.assertEqual(left,right)
        self.assertEqual(original,audit)
        expected = sorted(extra[:3],key=s.order)[:2]+[shared[2]]
        self.assertEqual(left,sorted(expected,key=s.cross.key))
        self.assertEqual(original['substitutions'],2)
        self.assertEqual(original['faces_changed'],1)
        self.assertEqual([r['source_index'] for r in original['displaced']],[1,2])
        self.assertFalse(original['passes'])

    def test_fallback_uses_fixed_order_among_shared_rows(self):
        shared = [row(i,'f1r',str(i)) for i in range(3)]
        new = row(3,'f1r','new')
        expected = sorted(shared,key=s.order)[:2]+[new]
        for audit in (False,True):
            chosen, report = s.select(shared,shared+[new],audit)
            self.assertEqual(chosen,sorted(expected,key=s.cross.key))
            self.assertEqual(report['substitutions'],1)

    def test_exposure_and_group_weighting_stay_distinct(self):
        self.assertEqual(s.exposure([row(1,'f1r','a')]),dict(lines=1,words=3,glyphs=4,events=7))
        groups = [dict(changes=dict.fromkeys(s.VIEWS,-.1),cells=dict.fromkeys(s.VIEWS,dict(lines=2))),
                  dict(changes=dict.fromkeys(s.VIEWS,.3),cells=dict.fromkeys(s.VIEWS,dict(lines=6)))]
        a,b = [s.summarize(groups,mode) for mode in (False,True)]
        s.base.near(a,b)
        for summary in a['summary'].values():
            self.assertAlmostEqual(summary['mean'],.1)
            self.assertAlmostEqual(summary['pooled'],.2)
            self.assertEqual(summary['negative_groups'],1)
        self.assertEqual(s.decide(a['summary']),'UNRESOLVED')


if __name__=='__main__':
    unittest.main()
