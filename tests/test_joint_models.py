import itertools,math,random,unittest
from src.statistics.joint_models import JointModels,MODELS,joint_context,mixture_loss
from src.statistics.development_models import CharacterModels,partition

class JointModelTests(unittest.TestCase):
    def test_normalization_all_strings(self):
        m=JointModels(['aa','ab','b','aaa'],alphabet='ab')
        for model in MODELS:
            for length in [1,2,3,4]:
                self.assertAlmostEqual(sum(2**-m.score(''.join(s),model)[0] for s in itertools.product('ab',repeat=length)),1,places=12)
    def test_baseline_exact(self):
        tokens=['aba','abb','b','aa'];a=CharacterModels(tokens,alphabet='ab');b=JointModels(tokens,alphabet='ab')
        for t in ['aba','bbb','a','bbbbb']:
            x,p=a.score(t,'M1P');y,d=b.score(t,'M1P');self.assertEqual(x,y);self.assertEqual(p,d['character_probabilities'])
        self.assertEqual(a.generate(9,'M1P',random.Random(2)),b.draw(9,'M1P',random.Random(2))[0])
    def test_backoff_hand_calculation(self):
        m=JointModels(['ab','aa'],alphabet='ab',strength=2)
        key=joint_context('a',2);back=m.probabilities('M1P',key[1:])
        self.assertAlmostEqual(m.probabilities('M2P',key)[0],(1+2*back[0])/4)
        missing=joint_context('bb',4)
        self.assertEqual(m.probabilities('M2P',missing),m.probabilities('M1P',missing[1:]))
        self.assertNotIn(('b','a',0,0),m.tables['M2P'])
    def test_whole_token_mixture_and_occurrence_weights(self):
        m=JointModels(['aa','aa','ab'],alphabet='ab')
        for base in ['M1P','M2P']:
            char,_=m.score('aa',base);mix,d=m.score('aa',base+'_LEX')
            self.assertAlmostEqual(d['lexical_probability'],2/3)
            self.assertAlmostEqual(2**-mix,.5*2**-char+.5*2/3)
    def test_unseen_exact_one_bit_and_missing_length(self):
        m=JointModels(['aa','ab'],alphabet='ab')
        for base in ['M1P','M2P']:
            a,_=m.score('bb',base);b,d=m.score('bb',base+'_LEX');self.assertEqual(b,a+1)
            a,_=m.score('bbb',base);b,d=m.score('bbb',base+'_LEX');self.assertEqual(a,b)
            self.assertTrue(d['missing_fitting_length']);self.assertEqual(d['lexical_weight'],0)
            w,fb,branch=m.draw(3,base+'_LEX',random.Random(3));self.assertTrue(fb);self.assertEqual(branch,'character_fallback');self.assertEqual(len(w),3)
    def test_log_sum_stability(self):
        self.assertEqual(mixture_loss(10000,0),10001)
        self.assertAlmostEqual(mixture_loss(10000,.25),3)
        for args in [(1,-.1),(1,1.1),(float('inf'),0)]:
            with self.assertRaises(ValueError):mixture_loss(*args)
    def test_single_branch_draw_per_token(self):
        class Stub:
            def __init__(self,x):self.x=x;self.calls=0;self.choices=0
            def random(self):self.calls+=1;return self.x
            def choice(self,seq):self.choices+=1;return seq[-1]
        m=JointModels(['ab','aa'],alphabet='ab')
        for kind in ['M1P_LEX','M2P_LEX']:
            r=Stub(.1);w,fb,branch=m.draw(2,kind,r);self.assertEqual(w,'aa');self.assertEqual((r.calls,r.choices),(1,1));self.assertEqual(branch,'lexical')
            r=Stub(.9);w,fb,branch=m.draw(2,kind,r);self.assertEqual((r.calls,r.choices),(3,0));self.assertEqual(branch,'character')
    def test_fitting_lexicon_isolation(self):
        records=[{'split':'train','folio_group':'f1','tokens':['aa']},{'split':'train','folio_group':'f2','tokens':['bb']}]
        fit,_=partition(records,{'f1':0,'f2':1},1);m=JointModels([t for r in fit for t in r['tokens']],alphabet='ab')
        self.assertNotIn('bb',m.lexical_counts);self.assertEqual(m.score('bb','M2P_LEX')[1]['lexical_probability'],0)
        for split in ['test','validation']:
            with self.assertRaises(ValueError):partition([{'split':split}],{},0)
    def test_lexical_fallback_and_capacity(self):
        m=JointModels(['aa','ab','b'],alphabet='ab');w,fb,branch=m.draw(3,'LEX',random.Random(0));self.assertTrue(fb);self.assertEqual(branch,'U_fallback')
        c=m.complexity('M2P_LEX');self.assertEqual(c['lexical_nonzero_cells'],3);self.assertEqual(c['lexical_parameter_bound'],1)
        self.assertEqual(c['total_nominal_parameter_bound'],c['nominal_parameter_bound']+1)
if __name__=='__main__':unittest.main()
