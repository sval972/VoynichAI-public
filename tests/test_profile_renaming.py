import unittest,math,itertools
from fractions import Fraction as F
from src.statistics.profile_renaming import *
from tools.E1154_oracle import DenseObjective,materialize,remap
from src.statistics.continuous_line import ContinuousLine
from src.statistics.exact_ngram_key import ExactNgramKey
from src.statistics.word_budget_sampling import ConditionalWordSampler
from src.statistics.noninitial_projection import kernel,score as tail_score
from src.statistics.emission_main_effect import sampler

class RenamedLaw:
    def __init__(self,law,gs,key):
        self.base=law;self.glyphs=tuple(gs);self.d={u:gs[key[i]] for i,u in enumerate(gs)};self.d.update({' ':' ',START:START,EOS:EOS});self.first={u:law.first[self.d[u]] for u in gs}
    def row(self,h):
        r=self.base.row(tuple(self.d[u] for u in h));return {u:r[self.d[u]] for u in (*self.glyphs,' ',EOS) if self.d[u] in r}

class RenamingTests(unittest.TestCase):
    def fixture(self):
        lines=['ab a cc','a b abc','cc a b','a aa cb','b a c'];gs=tuple('abc');a=ContinuousLine(lines,gs).lm.snapshot();b=ContinuousLine([mapped(x,gs,[1,2,0]) for x in lines],gs).lm.snapshot();return gs,a,b
    def test_sparse_dense_and_exact_exhaustive_objective(self):
        gs,a,b=self.fixture();law=FrozenRows(a);logs,exact=table(law,gs);terms,ws,_=counts(b,gs);obj=Objective(logs,terms,ws,3);otherlogs,cs,*_=materialize(a,b);other=DenseObjective(otherlogs,cs,3);K=6;weights={t:F(1) for n in (1,2,3) for t in itertools.product(range(K),repeat=n)};weights.update({k:F(v) for k,v in exact.items()});cnt={tuple(map(int,t)):int(w) for t,w in zip(terms,ws)};reference=ExactNgramKey(cnt,weights,K,3)
        for p in itertools.permutations(range(3)):
            full=(*p,3,4,5);r=reference.score(full);exactlog=math.log(r.numerator)-math.log(r.denominator);self.assertAlmostEqual(obj.score(p),exactlog,places=10);self.assertAlmostEqual(obj.score(p),other.score(p),places=11)
    def test_search_trajectory_and_honest_cap(self):
        gs,a,b=self.fixture();f=fit(a,b);logs,cs,*_=materialize(a,b);obj=DenseObjective(logs,cs,3)
        for run in f['runs']:self.assertLessEqual(obj.verify(run),1e-10)
        self.assertFalse(f['global_optimum_certified']);self.assertTrue(f['all_converged']);ls,_=table(FrozenRows(a),gs);ts,ws,_=counts(b,gs);s=Objective(ls,ts,ws,3);run=s.search(list(range(3)),cap=0);self.assertEqual(run['converged'],run['terminal_best_neighbor']['pair']is None)
    def test_renaming_normalization_and_missing_firstword(self):
        gs,a,b=self.fixture();key=[1,2,0];law=FrozenRows(a);renamed=RenamedLaw(law,gs,key);ka=kernel(ConditionalWordSampler(a));kb=kernel(sampler(renamed))
        for k in range(1,65):self.assertAlmostEqual(ka['word_count_log_probabilities'][k],kb['word_count_log_probabilities'][k],places=10)
        for u in gs:
            self.assertAlmostEqual(sum(renamed.row((' ',u)).values()),1.,places=12)
        tail='a bc';x=tail_score(renamed,kb,tail,3);y=tail_score(law,ka,mapped(tail,gs,key),3);self.assertAlmostEqual(x['conditional_tail_log_probability'],y['conditional_tail_log_probability'],places=11);self.assertEqual(mapped(tail,gs,key),remap(tail,list(gs),key));self.assertEqual([len(w) for w in tail.split(' ')],[len(w) for w in mapped(tail,gs,key).split(' ')])
    def test_invalid_bijections_special_symbols_and_support(self):
        for p in ([0,0,2],[0,1],[0,1,3],[True,1,2]):
            with self.assertRaises(ValueError):mapped('a b',tuple('abc'),p)
        with self.assertRaises(ValueError):mapped('a z',tuple('abc'),[0,1,2])
    def test_latent_identity_primary_decisions_and_query_scope(self):
        from tools.E1154_work import decision,query
        from src.statistics.persistent_profiles import mixtures
        rows=[dict(A=-3.,B=-3.),dict(A=-5.,B=-5.)];self.assertAlmostEqual(mixtures(rows,'2/5')['GROUP_STYLE'],-8.,places=12)
        bad=dict(FULL_over_RENAMED=dict(mean=.02,low=.01,high=.03),RENAMED_over_ONE_A=dict(mean=.02,low=.01,high=.03));good=dict(FULL_over_RENAMED=dict(mean=0.,low=-.001,high=.001),RENAMED_over_ONE_A=dict(mean=.02,low=.01,high=.03));self.assertEqual(decision([bad,bad]),'RENAMING_VERSION_INSUFFICIENT');self.assertEqual(decision([good,good]),'RENAMING_PREDICTIVELY_SUFFICIENT_AT_MARGIN');self.assertEqual(decision([good,bad]),'UNRESOLVED')
        for p in ('results/E1111/v1/ZL_EVA/occurrences.jsonl.gz','data/raw/a','../results/E1150/v1/ZL_EVA/fold0/prediction_1.json.gz'):
            with self.assertRaises(ValueError):query(p,{})
