import unittest,math,itertools
from fractions import Fraction as F
from decimal import Decimal as D,localcontext
from src.statistics.count_style_coupling import gamma_logs,quantile,orientation,evaluate,decision
from tools.E1144_oracle import tails,evaluate as independent,count_log
from src.statistics.profile_joint_generation import count_log as prequential

class CountStyleTests(unittest.TestCase):
    def test_integer_gamma_and_extreme_tail_decimal(self):
        for a,y in ((1,.1),(1,4.),(2,1.),(5,.2),(20,.01),(82,65.),(82,100.),(2,100.),(400,100.)):
            x=gamma_logs(a,y);z=tails(a,y)
            for p,q in zip(x,z):self.assertAlmostEqual(p,q,places=9)
            self.assertAlmostEqual(sum(math.exp(v) for v in x),1.,places=12)
        self.assertAlmostEqual(gamma_logs(1,.1)[1],-.1,places=12)

    def test_quantile_conservation_and_class_label_symmetry(self):
        for q in ('1/100','1/2','2/3','99/100'):
            x=quantile(q);lp,lq=tails(2,x);self.assertAlmostEqual(math.exp(lp),float(F(q)),places=13)
        for a,y in ((0,1.),(2,0.),(65537,1.)):
            with self.assertRaises(ValueError):gamma_logs(a,y)

    def test_exact_normalized_finite_count_class_analogue(self):
        # A finite quadrature teacher: Gamma-like latent atoms, two count rows
        # each normalized, low/high partition with exact prior. It checks the
        # complete count/class integration, not a claim of exact Gamma quadrature.
        prior=[F(1,4),F(1,4),F(1,2)];counts=[(F(3,4),F(1,4)),(F(1,2),F(1,2)),(F(1,4),F(3,4))];styles=[0,0,1];total=F(0)
        self.assertEqual(sum(p for p,s in zip(prior,styles) if s==0),F(1,2))
        for x,y in itertools.product(range(2),repeat=2):
            joint=[sum(p*row[x]*row[y] for p,row,s in zip(prior,counts,styles) if s==c) for c in range(2)];marginal=sum(p*row[x]*row[y] for p,row in zip(prior,counts));self.assertEqual(sum(joint),marginal);total+=marginal
            self.assertEqual(sum(j/marginal for j in joint),1)
        self.assertEqual(total,1)

    def test_orientation_integration_and_whole_count_accounting(self):
        from src.statistics.productive_q_words import EOS
        profiles={c:{'c2':[{'counts':{' ':s,EOS:2}}]} for c,s in (('A',8),('B',10))};o=orientation(profiles);self.assertEqual(o['low'],'A');ks=[3,8,5];ells=[{'A':-5.,'B':-7.}]*3;x=evaluate(ks,ells,'2/3','9',o);z=independent(ks,ells,'2/3','9',o,x['unit_threshold'])
        for k in ('gain_bits','MONOTONE_conditional_log_probability','INDEPENDENT_conditional_log_probability'):self.assertAlmostEqual(x[k],z[k],places=10)
        self.assertAlmostEqual(count_log(ks,'9'),prequential(ks,'9'),places=10)
        flat=evaluate(ks,[{'A':-2.,'B':-2.}]*3,'2/3','9',o);self.assertAlmostEqual(flat['gain_bits'],0.,places=12)

    def test_opposed_fixed_decisions_and_source_guard(self):
        from tools.E1144_io import allowed
        self.assertEqual(decision([dict(mean=.2,low=.1)]*2),'MONOTONE_COUNT_STYLE_CRITERION_MET')
        for bad in (dict(mean=.09,low=.05),dict(mean=.2,low=-.01),dict(mean=-.2,low=-.3)):
            self.assertEqual(decision([bad,dict(mean=.2,low=.1)]),'MONOTONE_COUNT_STYLE_CRITERION_NOT_MET')
        for p in ('results/E007/v1/metadata_loci.jsonl.gz','results/E1142/v1/metadata_frame.json','results/E1143/v1/ZL_EVA/fold0/cohort_0.json.gz','results/E1135/v1/x','data/raw/x','../results/E1122/x'):self.assertFalse(allowed(p),p)
