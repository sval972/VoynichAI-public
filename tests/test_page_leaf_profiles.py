import unittest,itertools,math,copy
from src.statistics.page_leaf_profiles import evaluate,support,decision
from tools.E1147_oracle import evaluate as independent,support as independent_support

class PageLeafTests(unittest.TestCase):
    def test_exact_finite_normalization_page_marginals_and_opposed_data(self):
        distributions={};page_marg={}
        for seq in itertools.product('ab',repeat=4):
            rs=[dict(source_index=i,page='p'+str(i//2),component_logs={c:math.log((.8 if u=='a' else .2) if c=='A' else (.2 if u=='a' else .8)) for c in ('A','B')}) for i,u in enumerate(seq)];x=evaluate(rs,'1/2');p=math.exp(x['GROUP_conditional_log_probability']);q=math.exp(x['PAGE_conditional_log_probability']);distributions[seq]=(p,q);page_marg.setdefault(seq[:2],[0.,0.]);page_marg[seq[:2]][0]+=p;page_marg[seq[:2]][1]+=q
        self.assertAlmostEqual(sum(p for p,q in distributions.values()),1.,places=12);self.assertAlmostEqual(sum(q for p,q in distributions.values()),1.,places=12)
        for p,q in page_marg.values():self.assertAlmostEqual(p,q,places=12)
        self.assertGreater(sum(p*math.log(p/q) for p,q in distributions.values()),0);self.assertLess(sum(q*math.log(p/q) for p,q in distributions.values()),0)

    def test_singlepage_identity_and_page_order_invariance(self):
        rs=[dict(source_index=i,page='p',component_logs={'A':-i-1.,'B':-4.+i/2}) for i in range(4)];x=evaluate(rs,'2/3');self.assertEqual(x['gain_bits'],0.);rs[2]['page']='q';rs[3]['page']='q';a=evaluate(rs,'2/3');b=evaluate(list(reversed(rs)),'2/3');self.assertAlmostEqual(a['gain_bits'],b['gain_bits'],places=12)
        for k in ('GROUP_conditional_log_probability','PAGE_conditional_log_probability','gain_bits'):self.assertAlmostEqual(a[k],independent(rs,'2/3')[k],places=12)

    def test_support_boundary_original_groups_pages(self):
        rs=[dict(group=f'g{g}',page=f'f{g}{side}') for g in range(10) for side in ('r','v')];self.assertTrue(support(rs)['passes']);self.assertEqual(support(rs),independent_support(rs));self.assertFalse(support(rs[:-2])['passes']);rs.append(dict(group='unknownclass',page='u'));self.assertEqual(support(rs)['singlepage_groups'],1)

    def test_opposed_direction_mixed_and_no_secondary_rescue(self):
        pos=dict(mean=.2,low=.1,high=.3);neg=dict(mean=-.2,low=-.3,high=-.1)
        self.assertEqual(decision([pos,pos]),'LEAF_EXCESS_COHERENCE_SUPPORTED');self.assertEqual(decision([neg,neg]),'PAGE_RESET_PREDICTIVE_ADVANTAGE');self.assertEqual(decision([pos,neg]),'UNRESOLVED_AT_REGISTERED_MARGIN');x=dict(mean=.09,low=.05,high=.1,pooled_bits_per_glyph=99.);self.assertEqual(decision([x,x]),'UNRESOLVED_AT_REGISTERED_MARGIN')

    def test_original_source_guards(self):
        from tools.E1147_io import allowed
        for p in ('results/E007/v1/metadata_loci.jsonl.gz','results/E1142/v1/metadata_frame.json','results/E1146/physical/navigation.png','results/E1145/v1/a','results/E1135/v1/a','data/raw/a','../results/E1122/a'):self.assertFalse(allowed(p),p)
        self.assertTrue(allowed('results/E1142/v1/ZL_EVA/fold0/prediction_23.json.gz'))
