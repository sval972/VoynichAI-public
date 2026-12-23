import unittest,math,json
from src.statistics.segment_character_prior import fit,Prior

class Tests(unittest.TestCase):
    def test_unigram(self):
        m=fit(['ab'],0);p=Prior(m)
        for event,value in enumerate([.3,.3,.3,.1]):self.assertAlmostEqual(p.probability([],event),value)
        self.assertAlmostEqual(p.score('ab',0)['log_probability'],3*math.log(.3))
    def test_context(self):
        p=Prior(fit(['ab'],1,tau=2))
        self.assertAlmostEqual(p.probability([-1],0),1.6/3)
        self.assertAlmostEqual(p.probability([0],1),1.6/3)
        self.assertAlmostEqual(p.probability([1],2),1.6/3)
    def test_boundary(self):
        m=fit(['a','b'],2);rows={tuple(r['context']):dict(r['counts']) for r in m['rows']}
        self.assertEqual(rows[(0,)],{m['end']:1});self.assertNotIn((0,1),rows)
        self.assertEqual(rows[(-1,-1)],{0:1,1:1})
    def test_unknown(self):
        p=Prior(fit(['ab'],2));self.assertEqual(p.score('?',2)['unknown_occurrences'],1)
        self.assertEqual(p.score('?',2),p.score('β',2))
    def test_empty(self):
        p=Prior(fit([''],2));s=p.score('',2);self.assertEqual(s['events'],1);self.assertTrue(math.isfinite(s['log_probability']))
    def test_normalized(self):
        p=Prior(fit(['aa','b'],5))
        for context in [[],[-1],[-1]*5,[p.model['unknown']]*5,[0,1,0]]:self.assertAlmostEqual(sum(p.probability(context,c) for c in range(p.V)),1)
    def test_unicode_literal(self):
        m=fit(['a\u0301','á','\x00'],2);self.assertEqual(len(m['alphabet']),4)
        self.assertEqual(Prior(m).score('\x00',2)['unknown_occurrences'],0)
    def test_serialization_no_mutation(self):
        m=fit(['ab'],2);before=json.dumps(m,sort_keys=True);Prior(m).score('???',2);self.assertEqual(json.dumps(m,sort_keys=True),before)
        self.assertEqual(Prior(json.loads(before)).score('a',2),Prior(m).score('a',2))
    def test_invalid(self):
        for args in [([],),(['a'],True),(['a'],9),(['a'],1,0),(['a'],1,.5,float('inf')),([1],)]:
            with self.assertRaises(ValueError):fit(*args)
        p=Prior(fit(['a'],1))
        for text,order in [(1,1),('a',True),('a',2)]:
            with self.assertRaises(ValueError):p.score(text,order)
        with self.assertRaises(ValueError):p.probability([-2],0)

if __name__=='__main__':unittest.main()
