import itertools,random,unittest
from fractions import Fraction as F
from src.statistics.productive_q_words import (StoppedUnits,WordPrior,ProductiveQ,
    START,EOS,MODELS,integer_cdf,select,bernoulli,GenerationCensor)
from src.statistics.backoff_canonical_surface_probability import BackoffCanonicalSurfaceModel

ALPHABET=('a','q','y')
RECORDS=[dict(word=tuple(w),role='OTHER',previous_end=p) for w,p in
         [('a','a'),('qa','y'),('ay','a'),('qay','y'),('qa','y'),('a','y')]]

class FixedRng:
    def __init__(self,value):self.value=value
    def randrange(self,n):return self.value % n

class ProductiveQTests(unittest.TestCase):
    def test_existing_qualified_backoff_reference(self):
        records=[(r['word'],r['role']) for r in RECORDS]
        for forbidden in (None,'q'):
            fit=[(w,role) for w,role in records if w[0]!=forbidden]
            generic=StoppedUnits(fit,ALPHABET,forbidden)
            reference=BackoffCanonicalSurfaceModel('RAW',raw_alphabet='aqy').fit([(''.join(w),role) for w,role in fit])
            normalization=1-reference.next_probability('OTHER','^^','$')
            if forbidden:normalization-=reference.next_probability('OTHER','^^',forbidden)
            for n in range(1,5):
                for word in itertools.product(ALPHABET,repeat=n):
                    if word[0]==forbidden:continue
                    self.assertEqual(generic.probability(word,'OTHER'),reference.canonical_probability(''.join(word),'OTHER')/normalization)

    def test_complete_prefix_mass_with_eos_stopping(self):
        for forbidden in (None,'q'):
            lm=StoppedUnits([(('a','y'),'OTHER')],ALPHABET,forbidden)
            for limit in (1,2,3,4):
                mass=F(0)
                for n in range(1,limit):
                    mass+=sum((lm.probability(w,'OTHER') for w in itertools.product(ALPHABET,repeat=n)),F(0))
                mass+=sum((lm.prefix_probability(w,'OTHER') for w in itertools.product(ALPHABET,repeat=limit)),F(0))
                self.assertEqual(mass,1)
            for context in itertools.product((*ALPHABET,START),repeat=2):
                self.assertEqual(sum(lm.row('OTHER',context)),1)
                self.assertGreaterEqual(lm.row('OTHER',context)[-1],lm.stopping_lower_bound())

    def test_empty_role_fallback_and_first_event_partition(self):
        prior=WordPrior([(('a',),'OTHER')],ALPHABET,'q')
        for role in ('OTHER','UNSEEN'):
            self.assertEqual(prior.first_mass(role,True)+prior.first_mass(role,False),1)
        self.assertEqual(prior.probability(('y',),'UNSEEN'),prior.lm.probability(('y',),'UNSEEN'))
        self.assertEqual(prior.probability((),'OTHER'),0)

    def test_charged_prefix_preimages_and_exceptions(self):
        model=ProductiveQ(RECORDS,ALPHABET)
        for n in range(1,4):
            for base in itertools.product(ALPHABET,repeat=n):
                if base[0]=='q':continue
                for previous in ('a','y'):
                    a=model.probabilities(base,'OTHER',previous)
                    b=model.probabilities(('q',)+base,'OTHER',previous)
                    for kind in ('WORD_Q','LOCAL_Q'):
                        self.assertEqual(2*(a[kind]+b[kind])-a['RAW']-b['RAW'],model.base.probability(base,'OTHER'))
        for word in (('q',),('q','q','a')):
            result=model.probabilities(word,'OTHER','y')
            self.assertEqual(result['LOCAL_Q'],result['RAW']/2)
            self.assertEqual(result['WORD_Q'],result['RAW']/2)

    def test_raw_event_adjustment_global_mass(self):
        model=ProductiveQ(RECORDS,ALPHABET)
        for role in ('OTHER','UNSEEN'):
            for b in (False,True):
                mass=model.raw.first_mass(role);p=model.adjusted_q(role,b)
                self.assertEqual(mass*(p/mass)+(1-mass)*((1-p)/(1-mass)),1)
                self.assertTrue(0<p<1)

    def test_exact_integer_samplers(self):
        probabilities=(F(1,6),F(1,3),F(1,2));cdf=integer_cdf(probabilities)
        counts=[0,0,0]
        for value in range(cdf[1]):counts[select(FixedRng(value),cdf)]+=1
        self.assertEqual([F(n,cdf[1]) for n in counts],list(probabilities))
        self.assertEqual(sum(bernoulli(FixedRng(i),F(3,7)) for i in range(7)),3)
        with self.assertRaises(ValueError):integer_cdf([F(1,3),F(1,3)])

    def test_snapshot_immutability_and_seeded_generation(self):
        model=ProductiveQ(RECORDS,ALPHABET);before=model.snapshot()
        for kind in MODELS:
            first=random.Random(123);second=random.Random(123)
            words1=[];words2=[];previous1=previous2='a'
            for _ in range(20):
                w1=model.sample(kind,first,'OTHER',previous1);previous1=w1[-1];words1.append(w1)
                w2=model.sample(kind,second,'OTHER',previous2);previous2=w2[-1];words2.append(w2)
                self.assertGreater(model.probabilities(w1,'OTHER','a')[kind],0)
            self.assertEqual(words1,words2)
        self.assertEqual(before,model.snapshot())

    def test_honest_cap_partial(self):
        lm=StoppedUnits([],ALPHABET)
        with self.assertRaises(GenerationCensor) as caught:lm.sample(FixedRng(0),'OTHER',cap=1)
        self.assertEqual(caught.exception.prefix,('a',))
        self.assertEqual(caught.exception.next_unit,'a')
        prior=WordPrior([(('a','a','a'),'OTHER')],ALPHABET,'q')
        with self.assertRaises(GenerationCensor) as caught:prior.sample(FixedRng(0),'OTHER',cap=1)
        self.assertEqual(caught.exception.full_word,('a','a','a'))

    def test_all_exception_fit_still_proper(self):
        model=ProductiveQ([dict(word=('q',),role='OTHER',previous_end='a')],ALPHABET)
        for w in (('a',),('q',),('q','a')):
            self.assertTrue(all(p>0 for p in model.probabilities(w,'OTHER','a').values()))
        self.assertEqual(sum(model.base.lm.initial('OTHER')[1]),1)

if __name__=='__main__':unittest.main()
