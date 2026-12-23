import unittest,math,copy,contextlib,io as stream
from tools import E1180_io as io
from tools.E1180_work import evaluate,decision
from tools.E1177_owned import make_models
from tests.test_tail_hidden_spaces import add_owned_arrivals
from src.statistics.eligible_line import FrozenRows
from src.statistics.continuous_line import ContinuousLine
from src.statistics import count_hidden
from src.statistics.tail_hidden_spaces import Projector as FixedK
from src.statistics.emission_main_effect import sampler
from src.statistics.noninitial_projection import kernel

class PipelineTests(unittest.TestCase):
    def test_complete_pipeline_exact_priors_class_mixtures_and_no_K(self):
        models=add_owned_arrivals(make_models());records={};fits={}
        for v,fs in models.items():
            records[v]=[dict(source_index=f*2+i,locus=f'OWNED{f}_{i}',page='OWNED',group=f'OWNED{f}',fold=f,analysis_role='train',G_tail='abca',glyphs=4) for f in range(5) for i in range(2)]
            fits[v]={str(f):[f'OWNED{j}' for j in range(5) if j!=f] for f in range(5)}
            for f in fs:
                f['mu']='4/1';f['extended_kernels']={m:{c:dict(glyphs=k['glyphs'],r0=k['arrival_mass'],count_logs=k['word_count_log_probabilities']) for c,k in cs.items()} for m,cs in f['kernels']['models'].items()}
        old=copy.deepcopy(models);a={};b={}
        with contextlib.redirect_stdout(stream.StringIO()):
            x=evaluate(records,models,fits,False,lambda p,z:a.update({p:z}),lambda:None,lambda z:None)
            y=evaluate(records,models,fits,True,lambda p,z:b.update({p:z}),lambda:None,lambda z:None)
        io.near(a,b);io.near(x,y);self.assertEqual(models,old)
        wrong=copy.deepcopy(records);wrong['ZL_EVA'][0]['K']=3
        with self.assertRaises(AssertionError):evaluate(wrong,models,fits,False,lambda *a:None,lambda:None,lambda a:None)
        yes=dict(mean=.006,low=.001,high=.01);no=dict(mean=-.006,low=-.01,high=-.001)
        self.assertEqual(decision([yes,yes]),'CONTEXT_ADVANTAGE_WITH_COUNTS_HIDDEN');self.assertEqual(decision([no,no]),'EMISSION_ADVANTAGE_WITH_COUNTS_HIDDEN');self.assertEqual(decision([{**yes,'mean':.005},yes]),'UNRESOLVED_WITH_COUNTS_HIDDEN')

    def test_old_fixed_K_is_exact_coefficient_and_all_mask_mass(self):
        snap=ContinuousLine(['ab ba a','a b aba'],('a','b')).lm.snapshot();law=FrozenRows(snap);old=kernel(sampler(law));new=count_hidden.boundary(law,64);p=count_hidden.Projector(law,new);q=FixedK(law,old)
        G='ababa';r=p.line(G);raw=[]
        for K in range(2,len(G)+2):
            z=q.score(G,K,old['word_count_log_probabilities'][K]);raw.append(z['raw_G_K_log_probability']);self.assertAlmostEqual(z['raw_G_K_log_probability'],r['raw_count_coefficients_log'][K-2],places=11)
        # Uncounted two-state recursion, no polynomial and no observed count.
        a,b=new['r0'][0],0.
        for i,u in enumerate(G[1:],1):
            h0=(' ',G[0]) if i==1 else (G[i-2],G[i-1]);h1=(' ',G[i-1]);ra,rb=law.row(h0),law.row(h1);a,b=a*float(ra[u])+b*float(rb[u]),(a*float(ra[' '])+b*float(rb[' ']))*float(law.row((G[i-1],' '))[u])
        from src.statistics.productive_q_words import EOS
        total=a*float(law.row((G[-2],G[-1]))[EOS])+b*float(law.row((' ',G[-1]))[EOS]);self.assertAlmostEqual(sum(math.exp(x) for x in raw),total,places=14)

if __name__=='__main__':unittest.main()
