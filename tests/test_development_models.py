import itertools,math,random,unittest
from src.statistics.development_models import *

class DevelopmentModelTests(unittest.TestCase):
    def test_hand_calculated_backoff_and_normalization(self):
        m=CharacterModels(['ab','aa'],alphabet='ab',alpha=.5,strength=2)
        self.assertEqual(m.probabilities('U',()),(.7,.3))
        # Starts: two a; transitions after a: one a, one b.
        self.assertAlmostEqual(m.probabilities('M1',('^',))[0],.85)
        self.assertAlmostEqual(m.probabilities('M1',('a',))[0],.6)
        self.assertEqual(m.probabilities('M1',('b',)),(.7,.3))
        for model in MODELS:
            for token in ['aaa','bbb','aba']:
                for i in range(len(token)):
                    p=m.probabilities(model,context(model,token[:i],len(token)))
                    self.assertAlmostEqual(sum(p),1);self.assertGreater(min(p),0)
    def test_short_string_total_probability(self):
        m=CharacterModels(['ab','aaa','b'],alphabet='ab')
        for model in MODELS:
            for length in [1,2,3]:
                mass=sum(2**(-m.score(''.join(s),model)[0]) for s in itertools.product('ab',repeat=length))
                self.assertAlmostEqual(mass,1,places=12)
    def test_start_contexts_do_not_cross_tokens(self):
        m=CharacterModels(['ab','ba'],alphabet='ab')
        self.assertEqual(m.tables['M1'][('^',)],Counter({'a':1,'b':1}))
        self.assertNotIn(('b','b'),m.tables['M2'])
        self.assertEqual(position_bin(0,1),(1,0));self.assertEqual(position_bin(2,4),(0,1))
    def test_score_is_product_of_returned_probabilities(self):
        m=CharacterModels(['abc','aac'],alphabet='abc')
        for kind in MODELS:
            loss,p=m.score('bca',kind)
            self.assertAlmostEqual(loss,-math.log2(math.prod(p)))
    def test_sampler_uses_declared_distribution(self):
        m=CharacterModels(['a']*6+['b']*2,alphabet='ab')
        class Fixed:
            def __init__(self,x):self.x=x
            def random(self):return self.x
        for kind in MODELS:
            cut=m.probabilities(kind,context(kind,'',1))[0]
            self.assertEqual(m.generate(1,kind,Fixed(cut/2)),'a')
            self.assertEqual(m.generate(1,kind,Fixed((1+cut)/2)),'b')
    def test_generation_length_seed_and_lexical_isolation(self):
        m=CharacterModels(['ab','aa'],alphabet='ab')
        for kind in MODELS:
            a=m.generate(9,kind,seeded('toy',kind));b=m.generate(9,kind,seeded('toy',kind))
            self.assertEqual(a,b);self.assertEqual(len(a),9)
        word,fallback=m.lexical(2,random.Random(2));self.assertIn(word,{'aa','ab'});self.assertFalse(fallback)
        word,fallback=m.lexical(3,random.Random(2));self.assertEqual(len(word),3);self.assertTrue(fallback)
        self.assertNotIn('bb',m.vocabulary)
    def test_folio_gate_and_evaluation_token_isolation(self):
        records=[{'split':'train','folio_group':'a','tokens':['aa']},{'split':'train','folio_group':'b','tokens':['bb']}]
        fit,evaluation=partition(records,{'a':0,'b':1},1)
        m=CharacterModels([t for r in fit for t in r['tokens']],alphabet='ab');snapshot=m.snapshot()
        records[1]['tokens']=['ba']
        fit2,_=partition(records,{'a':0,'b':1},1)
        self.assertEqual(snapshot,CharacterModels([t for r in fit2 for t in r['tokens']],alphabet='ab').snapshot())
        for split in ['validation','test']:
            with self.assertRaises(ValueError):partition([{'split':split}],{},1)
    def test_bad_units_and_smoothing_rejected(self):
        for tokens in [[],[''],['w'],['a b']]:
            with self.assertRaises(ValueError):CharacterModels(tokens)
        with self.assertRaises(ValueError):CharacterModels(['a'],strength=0)
        with self.assertRaises(ValueError):CharacterModels(['a'],alphabet='a^')

if __name__=='__main__':unittest.main()
