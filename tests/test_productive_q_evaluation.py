import unittest
from fractions import Fraction as F
from src.statistics.productive_q_evaluation import bits,score_summary,generation_metrics,MODELS

class ProductiveQEvaluationTests(unittest.TestCase):
    def test_full_word_bits_and_group_weighting(self):
        self.assertEqual(bits(F(1,8)),3)
        rows=[]
        for group,n,fold in (('g1',1,0),('g2',3,1)):
            for _ in range(n):
                rows.append(dict(group=group,fold=fold,p={m:F(1,4) if m=='LOCAL_Q' else F(1,8) for m in MODELS}))
        result=score_summary(rows)
        self.assertEqual(result['gains']['local_over_rawqy']['equal_group'],1)
        self.assertEqual(result['gains']['local_over_rawqy']['low'],1)
        self.assertEqual(result['gains']['local_over_rawqy']['high'],1)
        with self.assertRaises(ValueError):score_summary(rows+[dict(rows[0],fold=2)])

    def test_actual_generated_history_and_recurrence(self):
        lines=[dict(locus='f1r.1',group='g1',first_supplied=('a',),
                    generated_words=[('y',),('q','a'),('y',),('q','a')],censor=None)]
        native={'g1':[('y',),('q','a'),('y',),('q','a')]}
        result=generation_metrics(lines,'q','y',native)
        self.assertEqual(result['q_delta'],1)
        self.assertEqual(result['mean_absolute_reuse_error'],0)
        self.assertEqual(result['groups'][0]['reuse'],.5)
        self.assertTrue(result['complete'])

    def test_censor_preserved_not_treated_as_complete(self):
        lines=[dict(locus='f1r.1',group='g1',first_supplied=('a',),generated_words=[('a',)],
                    censor=dict(index=2,prefix=['a'],next_unit='a',stage='RAW'))]
        result=generation_metrics(lines,'q','y',{'g1':[('a',),('a',)]})
        self.assertFalse(result['complete'])
        self.assertEqual(len(result['censors']),1)
        self.assertIsNone(result['q_delta'])

if __name__=='__main__':unittest.main()
