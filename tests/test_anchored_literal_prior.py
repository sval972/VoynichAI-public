import unittest,copy
from fractions import Fraction
from src.statistics.exact_char_prior import fit_prior,ExactCharPrior
from src.statistics.anchored_literal_prior import ProductCountPrior,map_space,enumerate_maps,preference_summary

def q(units=['x','y','x'],pool='AB',known=None):
    d={u:[{'kind':'LITERAL','text':c} for c in pool] for u in set(units)}
    if known:
        for u,c in known.items():d[u]=[{'kind':'LITERAL','text':c}]
    return dict(units=list(units),domains=d,literal_values_distinct=True)
class Tests(unittest.TestCase):
    def test_bijections(self):self.assertEqual(map_space(q())['maps'],2)
    def test_unused_values(self):self.assertEqual(map_space(q(['x'],'ABC'))['maps'],3)
    def test_known_only(self):self.assertEqual(len(list(enumerate_maps(q(['x'],'A'),1))),1)
    def test_known_and_unknown(self):self.assertEqual(map_space(q(['x','y','z'],'AB',{'z':'C'}))['maps'],2)
    def test_impossible_injection(self):self.assertEqual(map_space(q(['x','y','z']))['maps'],0)
    def test_budget_refusal(self):
        with self.assertRaisesRegex(ValueError,'NOT_RUN'):list(enumerate_maps(q(),1))
    def test_zero_budget(self):
        with self.assertRaises(ValueError):list(enumerate_maps(q(),0))
    def test_no_units(self):
        with self.assertRaises(ValueError):map_space(q([]))
    def test_unobserved_padding(self):
        r=q();r['domains']['z']=r['domains']['x']
        with self.assertRaises(ValueError):map_space(r)
    def test_duplicate_anchor(self):
        with self.assertRaises(ValueError):map_space(q(known={'x':'A','y':'A'}))
    def test_anchor_overlap(self):
        with self.assertRaises(ValueError):map_space(q(['x','y'],'AB',{'x':'A'}))
    def test_null_rejected(self):
        r=q();r['domains']['x']=[{'kind':'NULL'}]
        with self.assertRaises(ValueError):map_space(r)
    def test_chunk_rejected(self):
        with self.assertRaises(ValueError):map_space(q(['x'],known={'x':'AB'}))
    def test_noncommon_pool(self):
        r=q();r['domains']['x'].append({'kind':'LITERAL','text':'C'})
        with self.assertRaises(ValueError):map_space(r)
    def test_domain_duplicates(self):
        with self.assertRaises(ValueError):map_space(q(pool='AA'))
    def test_exact_direct_parity(self):
        for order in [0,2]:
            m=fit_prior(['ABABC','CAB'],order);p=ProductCountPrior(m);d=ExactCharPrior(m)
            for s in ['','A','ABC','CABAB','X','XXAB']:self.assertEqual(p.score(s),d.score(s))
    def test_eos_included(self):
        m=fit_prior(['A'],0);self.assertEqual(ProductCountPrior(m).score(''),ExactCharPrior(m).probability((),'<EOS>'))
    def test_uniform_tie(self):
        r,b,t=preference_summary(enumerate_maps(q(),2),{'U0':fit_prior(['AB'],0)});self.assertEqual(t['U0'],[0,1])
    def test_favored_true_key(self):
        r,b,t=preference_summary(enumerate_maps(q(['x','x','y']),2),{'U0':fit_prior(['AAAAB'],0)});self.assertEqual(t['U0'],[0])
    def test_exact_integer_fraction(self):self.assertIsInstance(ProductCountPrior(fit_prior(['A'],2)).score('A'),Fraction)
    def test_immutable(self):
        r=q();old=copy.deepcopy(r);list(enumerate_maps(r,2));self.assertEqual(r,old)
    def test_repeated_unit_common_key(self):self.assertEqual([r['projected_text'] for r in enumerate_maps(q(),2)],['ABA','BAB'])
    def test_unicode(self):self.assertEqual({r['projected_text'] for r in enumerate_maps(q(['x'],'اب'),2)},{'ا','ب'})
    def test_domain_order_indices(self):self.assertEqual(next(enumerate_maps(q(pool='BA'),2))['assignment_indices'],[1,0])
if __name__=='__main__':unittest.main()
