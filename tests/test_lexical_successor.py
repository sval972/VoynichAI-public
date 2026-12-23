import unittest,copy,itertools,math,tempfile,json,gzip,hashlib
from pathlib import Path
from fractions import Fraction as F
from collections import Counter,defaultdict
from unittest.mock import patch
from src.statistics import lexical_successor as p
from tools import lexical_successor_oracle as o,E1176_io as io,E1171 as base
from tools.E1176_work import evaluate
from src.statistics.continuous_line import ContinuousLine

WORDS=('aa','ab','ba','bb')
class Toy:
    alphabet=('a','b')
    def __init__(self,ps):self.ps={w:F(v) for w,v in zip(WORDS,ps)};assert sum(self.ps.values())==1
    def word_log(self,w,m,previous):return math.log(float(self.ps[w]))
    def first_probs(self,m,previous):return [float(sum((v for w,v in self.ps.items() if w[0]==u),F(0))) for u in self.alphabet]

def kernels():return [Toy(('2/5','2/5','1/10','1/10')),Toy(('1/10','1/10','2/5','2/5'))]
def tables(module=p,initial_only=False):
    pair={};freq={}
    for role in ('BODY','LAST'):
        if initial_only:rows={'aa':dict(aa=5,ab=5),'bb':dict(ba=5,bb=5)}
        else:rows={'aa':dict(ab=10),'ab':dict(aa=10),'ba':dict(bb=10),'bb':dict(ba=10)}
        c=Counter()
        for prev,counts in rows.items():pair[role,prev]=counts;c.update(counts)
        freq[role]=c
    return module.Tables(freq,pair)

class LexicalTests(unittest.TestCase):
    def test_exact_finite_normalization_all_initials_and_filter_states(self):
        t=tables();ks=kernels();a=p.State(t,ks,F(3,7));b=o.State(tables(o),ks,F(3,7));wf=[F(3,7),F(4,7)];wl=wf[:];wb=wf[:]
        for previous,m,actual in [(None,3,'aa'),('aa',2,'ab'),('ab',1,'aa'),(None,3,'ba'),('ba',2,'bb'),('bb',1,'ba')]:
            records={};reference={};role='FIRST' if previous is None else 'LAST' if m==1 else 'BODY'
            for w in WORDS:
                dc=[];lc=[]
                for k in ks:
                    d=k.ps[w] if role=='FIRST' else (t.freq[role].get(w,0)+20*k.ps[w])/F(t.nt[role]+20)
                    c={} if role=='FIRST' else t.pairs.get((role,previous),{});l=(c.get(w,0)+20*d)/F(sum(c.values())+20);dc.append(d);lc.append(l)
                reference[w]=dict(d=dc,l=lc,FREQUENCY=sum((q*x for q,x in zip(wf,dc)),F(0)),LEXICAL=sum((q*x for q,x in zip(wl,lc)),F(0)),FULL=sum((q*k.ps[w] for q,k in zip(wb,ks)),F(0)),shadow=sum((q*x for q,x in zip(wl,dc)),F(0)))
            for w in WORDS:
                initial=w[0];mass=sum((x['LEXICAL'] for v,x in reference.items() if v[0]==initial),F(0));shadowmass=sum((x['shadow'] for v,x in reference.items() if v[0]==initial),F(0));reference[w]['FIRST_MATCHED']=mass*reference[w]['shadow']/shadowmass
                rec=a.predict(w,m,previous);other=b.predict(w,m,previous);io.near(rec,other);records[w]=rec
                for mode in ('FREQUENCY','LEXICAL','FIRST_MATCHED','FULL'):self.assertAlmostEqual(math.exp(rec['logp'][mode]),float(reference[w][mode]),places=13)
            for mode in ('FREQUENCY','LEXICAL','FIRST_MATCHED','FULL'):self.assertAlmostEqual(sum(math.exp(r['logp'][mode]) for r in records.values()),1,places=13)
            for letter in ('a','b'):
                for mode in ('LEXICAL','FIRST_MATCHED'):self.assertAlmostEqual(sum(math.exp(records[w]['logp'][mode]) for w in WORDS if w[0]==letter),records['aa']['lexical_first_probabilities'][('a','b').index(letter)],places=13)
            a.observe(records[actual]);b.observe(records[actual]);wf=[q*x/reference[actual]['FREQUENCY'] for q,x in zip(wf,reference[actual]['d'])];wl=[q*x/reference[actual]['LEXICAL'] for q,x in zip(wl,reference[actual]['l'])];wb=[q*k.ps[actual]/reference[actual]['FULL'] for q,k in zip(wb,ks)]
            self.assertTrue(all(abs(math.exp(x)-float(y))<1e-13 for x,y in zip(a.f,wf)));self.assertTrue(all(abs(math.exp(x)-float(y))<1e-13 for x,y in zip(a.l,wl)))
    def test_initial_only_negative_and_within_initial_positive(self):
        s=p.State(tables(initial_only=True),kernels(),.5)
        for prev,word in [('aa','aa'),('aa','ab'),('bb','ba'),('bb','bb')]:
            rec=s.predict(word,2,prev);self.assertAlmostEqual(rec['logp']['LEXICAL'],rec['logp']['FIRST_MATCHED'],places=13)
        rec=s.predict('aa',2,'aa');self.assertGreater(rec['logp']['LEXICAL'],rec['logp']['FREQUENCY'])
        s=p.State(tables(),kernels(),.5);rec=s.predict('ab',2,'aa');self.assertGreater(rec['logp']['LEXICAL'],rec['logp']['FIRST_MATCHED']);self.assertGreater(rec['logp']['LEXICAL'],rec['logp']['FREQUENCY'])
    def test_complete_finite_group_probabilities_and_latent_telescoping(self):
        totals=Counter()
        for words in itertools.product(WORDS,repeat=4):
            state=p.State(tables(),kernels(),.4);logs=Counter()
            for i,w in enumerate(words):
                rec=state.predict(w,2-i%2,None if i%2==0 else words[i-1]);logs.update(rec['logp']);state.observe(rec)
            for mode,lp in state.joint_logs().items():self.assertAlmostEqual(lp,logs[mode],places=12)
            for mode,lp in logs.items():totals[mode]+=math.exp(lp)
        for v in totals.values():self.assertAlmostEqual(v,1,places=12)
    def test_unseen_first_zero_bodygain_no_count_update_and_group_reset(self):
        t=tables(initial_only=True);before=copy.deepcopy(t.snapshot());s=p.State(t,kernels(),.37);initial=s.predict('aa',3,None);s.observe(s.predict('aa',2,'aa'))
        self.assertNotEqual(s.f,s.l)
        for prev,m in [(None,3),('ab',2)]:
            r=s.predict('aa',m,prev);self.assertAlmostEqual(r['logp']['LEXICAL'],r['logp']['FIRST_MATCHED'],places=13)
            alternatives=[s.predict(w,m,prev) for w in WORDS];self.assertTrue(all(x['lexical_first_probabilities']==r['lexical_first_probabilities'] for x in alternatives))
        self.assertEqual(t.snapshot(),before);self.assertEqual(p.State(t,kernels(),.37).predict('aa',3,None),initial)
    def test_independent_training_roles_and_excluded_body_trap(self):
        class Trap(dict):
            def __getitem__(self,k):
                if k=='line':raise RuntimeError('Query body entered fitting')
                return super().__getitem__(k)
        rows=[dict(source_index=0,locus='OWNED0',group='fit',fold=0,line='aa ab ba'),Trap(group='query',fold=1)]
        a=p.fit(rows,{'fit'},1);b=o.fit(rows,{'fit'},1);self.assertEqual(a.snapshot(),b.snapshot());self.assertEqual(a.freq['BODY'],dict(ab=1));self.assertEqual(a.pairs['LAST','ab'],dict(ba=1));self.assertEqual(len(a.memberships),1)
    def test_real_word_kernel_first_marginals_and_complete_probabilities(self):
        snapshot=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b')).lm.snapshot();a=p.Kernel(snapshot);b=o.Kernel(snapshot)
        for m,previous in itertools.product((1,2,64),(None,'a','b')):
            aa=a.first_probs(m,previous);bb=b.first_probs(m,previous);self.assertAlmostEqual(sum(aa),1,places=12)
            for x,y in zip(aa,bb):self.assertAlmostEqual(x,y,places=12)
            for word in ('a','b','aba','bbb'):self.assertAlmostEqual(a.word_log(word,m,previous),b.word_log(word,m,previous),places=10)
    def test_support_gate_precedes_any_owned_query_probability(self):
        frames={};bundle={};allowed={}
        for view in io.VIEWS:
            rows=[dict(source_index=i,locus='OWNED'+str(i),group='OWNED'+str(i),fold=i%5,line='aa ab ba') for i in range(10)];frames[view]=rows;bundle[view]=[dict(fold=f,profiles={},prior_A=.5) for f in range(5)];allowed[view]={str(f):[r['group'] for r in rows if r['fold']!=f] for f in range(5)}
        saved={}
        with patch.object(p,'Kernel',side_effect=AssertionError('No score after support failure')):result=evaluate(frames,bundle,allowed,p,lambda name,x:saved.setdefault(name,x))
        self.assertEqual(result['outcome'],'UNASSESSABLE_LEXICAL_SUCCESSOR_SUPPORT');self.assertFalse(any('group_' in p for p in saved))
    def test_real_pass_scope_code_verifier_and_metadata_first(self):
        actual=io.R
        with tempfile.TemporaryDirectory(dir=actual/'tmp') as folder:
            root=Path(folder);self.assertTrue(root.resolve().is_relative_to(actual.resolve()));sources=dict(io.SOURCES);path=next(iter(sources));q=root/path;q.parent.mkdir(parents=True);b=gzip.compress(b'{"owned":true}',mtime=0);q.write_bytes(b);sources[path]=hashlib.sha256(b).hexdigest()
            with patch.object(io,'R',root),patch.object(base,'R',root),patch.object(io,'SOURCES',sources):
                r=io.Reader('producer',dict(sources=sources));self.assertEqual(r.read(path),dict(owned=True))
                with self.assertRaises(PermissionError):r.read(path)
                with self.assertRaises(PermissionError):r.read('data/raw/forbidden')
                with self.assertRaises(FileExistsError):io.Reader('producer',dict(sources=sources))
                with self.assertRaises(PermissionError):io.check({path:sources[path]})
        class Trap(dict):
            def __getitem__(self,k):
                if k=='line':raise RuntimeError('Protected feature accessed')
                return super().__getitem__(k)
        with self.assertRaises(AssertionError):io.validate_frame([Trap(group='protected')],dict(protected=dict(split='val',pages=[])),{},p.ALPHABET)
    def test_independent_bootstrap_and_full_primary_gate(self):
        groups=[dict(group=str(i),words=10,gains_bits={'LEXICAL_over_FREQUENCY':1.,'LEXICAL_over_FIRST_MATCHED':.2,'LEXICAL_over_FULL':1.}) for i in range(3)];a=p.bootstrap(groups,1176);b=o.bootstrap(groups,1176);io.near(a,b);self.assertEqual(p.decision([a,a]),'LEXICAL_SUCCESSOR_CRITERION_MET')
        full_bad=copy.deepcopy(groups);full_bad[0]['gains_bits']['LEXICAL_over_FULL']=-10.;self.assertEqual(p.decision([p.bootstrap(full_bad,1176)]*2),'CRITERION_NOT_MET')
        groups[0]['gains_bits']['LEXICAL_over_FIRST_MATCHED']=-1.;a=p.bootstrap(groups,1176);self.assertEqual(p.decision([a,a]),'CRITERION_NOT_MET');self.assertEqual(len(a['indices']),2000)
if __name__=='__main__':unittest.main()
