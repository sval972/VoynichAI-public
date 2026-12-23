import unittest,itertools,math,copy
from src.statistics.shared_word_extent import evaluate,nb_log
from tools.E1132_inputs import provided_groups,fixed_denominators
from src.statistics.cross_line_collision import cohort
class CountGivenRecurrenceTests(unittest.TestCase):
    def test_shared_independent_count_factors_cancel_every_tiny_case(self):
        for excess in itertools.product(range(4),repeat=3):
            prior=[nb_log(x,2,1) for x in excess];summed=0
            for outcomes in itertools.product((0,1),repeat=3):
                ps=[1/(x+4) if y==0 else 1-1/(x+4) for x,y in zip(excess,outcomes)];conditional=sum(math.log(p) for p in ps)
                result=evaluate(excess,2,[a+math.log(p) for a,p in zip(prior,ps)],prior)
                for model in ('SHARED','INDEPENDENT'):
                    recovered=result['full_group_log_probabilities'][model]-result['count_log_probabilities'][model]['full'];self.assertAlmostEqual(recovered,conditional,places=12)
                summed+=math.exp(conditional)
            self.assertAlmostEqual(summed,1,places=12)
    def test_original_count_identity_not_spelling_template(self):
        identity=dict(source_index=2,locus='f1r.1',page='f1r',group='f1',fold=0);original=dict(**identity,cuts=[2,4],stream=list('abcdef'));groups={'f1':[identity]};before=copy.deepcopy(original)
        out=provided_groups(groups,[original]);self.assertEqual(out,{'f1':[dict(**identity,provided_word_count=3)]});self.assertEqual(original,before);self.assertNotIn('stream',out['f1'][0]);self.assertNotIn('cuts',out['f1'][0])
        original['page']='f2r'
        with self.assertRaises(ValueError):provided_groups(groups,[original])
    def test_denominator_must_match_even_if_spelling_differs(self):
        a=cohort({'a':['a b c','a d e'],'singleton':['a b c']});b=cohort({'a':['x y z','p q r'],'singleton':['x y z']});fixed_denominators(a,b)
        with self.assertRaises(ValueError):fixed_denominators(a,cohort({'a':['x y','p q r'],'singleton':['x y z']}))
        with self.assertRaises(ValueError):fixed_denominators(a,cohort({'a':['x y z','p q r s'],'singleton':['x y z']}))
if __name__=='__main__':unittest.main()
