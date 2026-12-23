import itertools,random,unittest
from src.statistics.productive_q_words import ProductiveQ,MODELS
from tools.E1112_word_oracle import OracleModel

class OracleQualification(unittest.TestCase):
    def test_complete_fixture_densities_and_generation(self):
        records=[dict(word=tuple(w),role='OTHER',previous_end=p) for w,p in [('a','a'),('qa','y'),('ay','a'),('qay','y'),('qa','y')]]
        model=ProductiveQ(records,('a','q','y'));oracle=OracleModel(model.snapshot())
        for n in range(1,5):
            for word in itertools.product('aqy',repeat=n):
                for previous in ('a','y'):
                    self.assertEqual(model.probabilities(word,'OTHER',previous),oracle.density(word,'OTHER',previous))
        for name in MODELS:
            one=random.Random(928);two=random.Random(928);previous='a'
            for _ in range(50):
                expected=model.sample(name,one,'OTHER',previous)
                actual=oracle.sample(name,two,'OTHER',previous)
                self.assertEqual(expected,actual);previous=actual[-1]

if __name__=='__main__':unittest.main()
