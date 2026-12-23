import unittest,math,copy,contextlib,io as stream
from fractions import Fraction as F
from unittest.mock import patch
from tools import E1181_io as io,E1181_owned as owned
from tools.E1181_work import evaluate
from src.statistics import count_hidden_transport as p

class TransportTests(unittest.TestCase):
    def test_exact_class_and_fold_once_per_leaf(self):
        fs=[];exact={m:F(0) for m in p.MODELS}
        for f in range(5):
            pi=F(3,5);cs={m:{c:F((f+2)*(i+2)+(j+1),150) for j,c in enumerate(('A','B'))} for i,m in enumerate(p.MODELS)}
            fs.append(dict(fold=f,prior_A=str(pi),component_logs={m:{c:math.log(float(v)) for c,v in cs[m].items()} for m in p.MODELS}))
            for m in p.MODELS:exact[m]+=(pi*cs[m]['A']+(1-pi)*cs[m]['B'])/5
        for audit in (False,True):
            z=p.integrate(fs,audit)
            for m in p.MODELS:self.assertAlmostEqual(z['group_log_probabilities'][m],math.log(float(exact[m])),places=14)
        correct=sum([.9*.1,.1*.9,.1*.1,.1*.1,.1*.1])/5;redraw=(sum([.9,.1,.1,.1,.1])/5)**2;self.assertGreater(abs(correct-redraw),.02)
        once=.5*.9*.1+.5*.1*.9;redraw=(.5*.9+.5*.1)**2;self.assertGreater(abs(once-redraw),.1)
        self.assertGreater(abs(math.log(correct)-sum(math.log(x) for x in [.09,.09,.01,.01,.01])/5),.1)

    def test_q_only_and_hidden_K_cut_role_and_positions_invariance(self):
        scope=dict(groups=io.GROUPS,pages=io.PAGES);s=owned.split();g=io.GROUPS[0]
        a=[owned.occurrence(0,g,1,'',True),owned.occurrence(0,g,2,'ab')];b=[owned.occurrence(0,g,1,'qa',False,True,'LAST'),owned.occurrence(0,g,2,'b',False,False,'FIRST')];c=[owned.occurrence(0,g,1,'q'),owned.occurrence(0,g,2,'a'),owned.occurrence(0,g,3,'b')]
        for audit in (False,True):
            x=p.project(a,scope,s,io.ALPHABET,audit);self.assertEqual(x,p.project(b,scope,s,io.ALPHABET,audit));self.assertEqual(x,p.project(c,scope,s,io.ALPHABET,audit));self.assertEqual(x[0]['G_tail'],'qab');self.assertEqual(set(x[0]),{'source_index','locus','page','group','analysis_role','G_tail','glyphs'})
        with patch('src.statistics.noninitial_transport.json.loads',side_effect=RuntimeError('Body parsed')):
            with self.assertRaises(ValueError):p.project([owned.occurrence(0,'OUTSIDE',1,'a')],scope,s,io.ALPHABET)
        with self.assertRaises(ValueError):p.project([*a,a[0]],scope,s,io.ALPHABET)
        with self.assertRaises(ValueError):p.project([owned.occurrence(0,g,1,'w'),a[1]],scope,s,io.ALPHABET)

    def test_whole_pipeline_forward_reverse_parameter_immutability(self):
        ms=owned.models();records={v:[dict(source_index=i,locus=f'OWNED{i}',page='OWNED',group=f'OWNED{i//2}',analysis_role='validation',G_tail='abca',glyphs=4) for i in range(4)] for v in io.VIEWS};old=copy.deepcopy(ms);a={};b={}
        with contextlib.redirect_stdout(stream.StringIO()):
            x=evaluate(records,ms,False,lambda p,z:a.update({p:z}),lambda:None,lambda z:None);y=evaluate(records,ms,True,lambda p,z:b.update({p:z}),lambda:None,lambda z:None)
        io.near(a,b);io.near(x,y);self.assertEqual(ms,old)
        bad=copy.deepcopy(records);bad['ZL_EVA'][0]['K']=3
        with self.assertRaises(AssertionError):evaluate(bad,ms,False,lambda *a:None,lambda:None,lambda z:None)

    def test_standing_boundary_and_strict_primary(self):
        s=io.load(io.STANDING);r=dict(sources=io.ORIGINAL,passes_per_file=dict(producer=1,auditor=1),groups=io.GROUPS,pages=io.PAGES,qualification=dict(feasible=True),protocol_sha256='p',standing_sha256='s',code_freeze_sha256='c');a=dict(**{k:r[k] for k in ('sources','groups','pages','protocol_sha256','standing_sha256','code_freeze_sha256')},status='APPLIED_EXISTING_STANDING_HUMAN_GRANT',new_human_reply=False,human_instruction=s['human_instruction'],question_item_id=s['question_item_id']);io.guard(r,a,s)
        bad=copy.deepcopy(r);bad['groups'].append('f57')
        with self.assertRaises(AssertionError):io.guard(bad,a,s)
        with self.assertRaises(PermissionError):io.check(io.ORIGINAL)
        yes=dict(mean=.006,low=.001,high=.01);no=dict(mean=-.006,low=-.01,high=-.001)
        self.assertEqual(p.decision([yes,yes]),'CONTEXT_COUNT_HIDDEN_TRANSPORT_SUPPORTED');self.assertEqual(p.decision([no,no]),'EMISSION_COUNT_HIDDEN_TRANSPORT_SUPPORTED');self.assertEqual(p.decision([{**yes,'mean':.005},yes]),'COUNT_HIDDEN_TRANSPORT_UNRESOLVED')

if __name__=='__main__':unittest.main()
