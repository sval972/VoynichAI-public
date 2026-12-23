import unittest,math,itertools,copy,tempfile,gzip,hashlib
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
from src.statistics import tail_hidden_spaces as p
from tools import E1178_oracle as o,E1178_io as io
from tools.E1178_work import evaluate
from tools.E1178_owned import full_data
from tools.E1177_owned import make_models
from tests.test_hidden_spaces import FiniteLaw
from src.statistics.continuous_line import ContinuousLine,render
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows,sampler
from src.statistics.noninitial_projection import kernel
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from src.statistics.productive_q_words import START,EOS

def add_owned_arrivals(models):
    for fs in models.values():
        for f in fs:
            for m in p.MODELS:
                for c in ('A','B'):
                    law=FrozenRows(f['profiles'][c]) if m=='FULL_PROFILE' else TiltRows(f['global_snapshot'],f['bias_fits'][c]);row=law.row((START,law.glyphs[0]));end=row[EOS]/(row[EOS]+row[' ']);k=f['kernels']['models'][m][c];k['arrival_mass']=[float((1-end)*law.first[u]) for u in law.glyphs];k['first_word_end_probability']=float(end)
    return models

class TailHiddenTests(unittest.TestCase):
    def test_exhaustive_tail_masks_with_original_count_and_exact_products(self):
        snap=ContinuousLine(['aa b ab','b aa b','ba ab'],('a','b')).lm.snapshot();bias=dict(bias_exact={'a':'7/6','b':'3/2',' ':'5/4',EOS:'1'})
        for law,ref in [(FrozenRows(snap),LineOracle(snap)),(TiltRows(snap,bias),TiltOracle(snap,bias))]:
            k=kernel(sampler(law));left=p.Projector(law,k);right=o.Projector(ref,k);arrival=dict(zip(k['glyphs'],k['arrival_mass']))
            for n in range(2,7):
                for letters in itertools.product('ab',repeat=n):
                    G=''.join(letters)
                    for K in range(3,n+2):
                        exact=F(0)
                        for cuts in itertools.combinations(range(1,n),K-2):
                            tail=render(G,cuts);q=F.from_float(arrival[G[0]]);h=(' ',G[0])
                            for u in [*tail[1:],EOS]:q*=ref.row(h)[u];h=(h[-1],u)
                            exact+=q
                        normal=k['word_count_log_probabilities'][K];a=left.score(G,K,normal);b=right.score(G,K,normal);self.assertAlmostEqual(a['raw_G_K_log_probability'],math.log(float(exact)),places=11);self.assertAlmostEqual(a['conditional_G_log_probability'],math.log(float(exact))-normal,places=11);io.near(a,b)
    def test_entire_finite_hidden_firstword_law_normalizes(self):
        k=dict(glyphs=['a','b'],arrival_mass=[1/6,1/6],first_word_end_probability=2/3,word_count_log_probabilities=[None,math.log(2/3),math.log(1/3)])
        for cls in (p.Projector,o.Projector):
            model=cls(FiniteLaw(),k);mass=sum(math.exp(model.score(G,2,k['word_count_log_probabilities'][2])['conditional_G_log_probability']) for G in ('a','b'));self.assertAlmostEqual(mass,1.,places=14)
    def test_wrong_renormalization_and_visible_count_are_rejected(self):
        snap=ContinuousLine(['a ab b','b a ba'],('a','b')).lm.snapshot();law=FrozenRows(snap);k=kernel(sampler(law));normal=k['word_count_log_probabilities'][3]
        for cls,base in ((p.Projector,law),(o.Projector,LineOracle(snap))):
            bad=copy.deepcopy(k);total=sum(bad['arrival_mass']);bad['arrival_mass']=[v/total for v in bad['arrival_mass']]
            with self.assertRaises(ValueError):cls(base,bad)
            model=cls(base,k)
            with self.assertRaises(ValueError):model.score('aba',3,k['word_count_log_probabilities'][2])
            r=model.score('aba',3,normal);self.assertLess(r['arrival_mass_sum'],1);self.assertEqual(r['visible_words'],2);self.assertEqual(r['original_K'],3)
    def test_firstword_spelling_length_and_tail_cuts_cannot_change_score(self):
        frames={};allowed={}
        for view in io.VIEWS:
            rows=[dict(source_index=2*f+i,locus=f'OWNED{2*f+i}',page='OWNED',group=f'OWNED{f}',fold=f,line='q a a aa',K=4,glyphs=5,analysis_role='train') for f in range(5) for i in range(2)];frames[view]=rows;allowed[view]={str(f):[r['group'] for r in rows if r['fold']!=f] for f in range(5)}
        models=add_owned_arrivals(make_models());before=copy.deepcopy(models);a={};b={};c={};x=evaluate(frames,models,allowed,False,lambda path,obj:a.update({path:obj}),lambda:None,lambda obj:None)
        changed=copy.deepcopy(frames)
        for rows in changed.values():
            for r in rows:r['line']='rrrr a aa a';r['glyphs']=8
        y=evaluate(changed,models,allowed,False,lambda path,obj:b.update({path:obj}),lambda:None,lambda obj:None);z=evaluate(changed,models,allowed,True,lambda path,obj:c.update({path:obj}),lambda:None,lambda obj:None)
        self.assertEqual(a,b);self.assertEqual(x,y);io.near(b,c);io.near(y,z);self.assertEqual(models,before)
    def test_NEW_source_marker_and_metadata_before_spelling(self):
        class Trap(dict):
            def __getitem__(self,key):
                if key=='line':raise RuntimeError('No spelling')
                return super().__getitem__(key)
        with self.assertRaises(AssertionError):io.validate_frame([Trap(group='g',page='p')],{'g':dict(split='validation',pages=['p'])},{},io.ALPHABET)
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            folder=Path(d);self.assertTrue(folder.resolve().is_relative_to(io.R));path=folder/'owned.gz';raw=gzip.compress(b'{"owned":true}');path.write_bytes(raw);name=path.relative_to(io.R).as_posix();sources={name:hashlib.sha256(raw).hexdigest()}
            with patch.object(io,'SOURCES',sources),patch.object(io,'OUT',(folder/'out').relative_to(io.R).as_posix()):
                reader=io.Reader('producer',dict(sources=sources));self.assertEqual(reader.read(name),{'owned':True})
                with self.assertRaises(PermissionError):reader.read(name)
                with self.assertRaises(FileExistsError):io.Reader('producer',dict(sources=sources))
                with self.assertRaises(PermissionError):io.check(sources)
    def test_bootstrap_and_strict_tail_decision(self):
        gs=[dict(gain_bits=x,glyphs=9) for x in [-2,0,3,7]];io.near(p.bootstrap(gs,1178000),o.bootstrap(gs,1178000));yes=dict(mean=.006,low=.001,high=.01);no=dict(mean=-.006,low=-.01,high=-.001)
        self.assertEqual(p.decision([yes,yes]),'CONTEXT_ADVANTAGE_WITH_TAIL_SPACES_HIDDEN');self.assertEqual(p.decision([no,no]),'EMISSION_ADVANTAGE_WITH_TAIL_SPACES_HIDDEN');self.assertEqual(p.decision([yes,no]),'UNRESOLVED_WITH_TAIL_SPACES_HIDDEN');self.assertEqual(p.decision([{**yes,'mean':.005},yes]),'UNRESOLVED_WITH_TAIL_SPACES_HIDDEN')

if __name__=='__main__':unittest.main()
