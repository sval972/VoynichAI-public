import unittest,itertools,math,copy,json,gzip,hashlib,tempfile
from pathlib import Path
from fractions import Fraction as F
from unittest.mock import patch
from src.statistics import hidden_spaces as p
from tools import E1177_oracle as o,E1177_io as io
from tools.E1177_work import evaluate,validate_models
from tools.E1177_owned import snapshot,normalizers,make_models
from src.statistics.continuous_line import ContinuousLine,render
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows,sampler
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle
from src.statistics.productive_q_words import START,EOS

class FiniteLaw:
    glyphs=('a','b');first={'a':F(1,2),'b':F(1,2)}
    def row(self,h):
        if h[-1]==' ':return dict(a=F(1,2),b=F(1,2))
        if h[0]==START:return {'a':F(1,6),'b':F(1,6),' ':F(1,3),EOS:F(1,3)}
        return {EOS:F(1)}

class HiddenSpaceTests(unittest.TestCase):
    def test_all_tiny_glyphs_masks_and_count_coefficients(self):
        snap=ContinuousLine(['aa b ab','b aa b','ba ab'],('a','b')).lm.snapshot();bias=dict(bias_exact={'a':'7/6','b':'3/2',' ':'5/4',EOS:'1'})
        for law,ref in [(FrozenRows(snap),LineOracle(snap)),(TiltRows(snap,bias),TiltOracle(snap,bias))]:
            normal=sampler(law);left=p.Projector(law);right=o.Projector(ref)
            for n in range(1,7):
                for letters in itertools.product('ab',repeat=n):
                    G=''.join(letters)
                    for K in range(1,n+1):
                        exact=F(0)
                        for cuts in itertools.combinations(range(1,n),K-1):
                            line=render(G,cuts);q=ref.first[line[0]];h=(START,line[0])
                            for u in [*line[1:],EOS]:q*=ref.row(h)[u];h=(h[-1],u)
                            exact+=q
                        a=left.score(G,K,normal.word_log(K));b=right.score(G,K,normal.word_log(K))
                        self.assertAlmostEqual(a['raw_G_K_log_probability'],math.log(float(exact)),places=11);io.near(a,b)
    def test_complete_finite_normalization_and_edge_counts(self):
        law=FiniteLaw()
        for cls in (p.Projector,o.Projector):
            model=cls(law)
            for K,countmass in [(1,F(2,3)),(2,F(1,3))]:
                mass=math.fsum(math.exp(model.score(''.join(x),K,math.log(float(countmass)))['conditional_G_log_probability']) for n in range(K,3) for x in itertools.product('ab',repeat=n))
                self.assertAlmostEqual(mass,1.,places=14)
            for G,K in [('',1),('a',0),('a',2),('a',True),('x',1)]:
                with self.assertRaises(ValueError):model.score(G,K,math.log(.5))
    def test_analytic_owned_count_law_independently_matches_absorption(self):
        snap=snapshot(4,('a','b'));bias=dict(bias_exact={'a':'1.2','b':'0.7',' ':'1.3',EOS:'1'})
        for law in (FrozenRows(snap),TiltRows(snap,bias)):
            analytical=normalizers(law)['word_count_log_probabilities'];solver=sampler(law)
            for K in (1,2,3,16,64):self.assertAlmostEqual(analytical[K],solver.word_log(K),places=10)
    def small_data(self):
        frames={};allowed={}
        for view in io.VIEWS:
            rows=[dict(source_index=2*f+i,locus=f'OWNED{2*f+i}',page='OWNED',group=f'OWNED{f}',fold=f,line='a a aa',K=3,glyphs=4,analysis_role='train') for f in range(5) for i in range(2)]
            frames[view]=rows;allowed[view]={str(f):[r['group'] for r in rows if r['fold']!=f] for f in range(5)}
        return frames,allowed
    def test_original_space_positions_absent_and_full_native_schema(self):
        frames,allowed=self.small_data();models=make_models();original=copy.deepcopy(models);first={};second={};third={}
        a=evaluate(frames,models,allowed,False,lambda path,x:first.update({path:x}),lambda:None,lambda x:None)
        other=copy.deepcopy(frames)
        for rows in other.values():
            for r in rows:r['line']='a aa a'
        b=evaluate(other,models,allowed,False,lambda path,x:second.update({path:x}),lambda:None,lambda x:None)
        c=evaluate(other,models,allowed,True,lambda path,x:third.update({path:x}),lambda:None,lambda x:None)
        self.assertEqual(first,second);self.assertEqual(a,b);io.near(first,third);io.near(b,c);self.assertEqual(models,original)
        # Per-line filters and direct group mixtures are independently checked in evaluate.
    def test_bad_normalizer_rejected_before_glyph_probability(self):
        models=make_models();models['ZL_EVA'][0]['kernels']['models']['FULL_PROFILE']['A']['word_count_log_probabilities'][3]=0.
        with patch.object(p,'Projector',side_effect=AssertionError('No scoring')):
            with self.assertRaises(AssertionError):validate_models(models)
    def test_metadata_gate_before_spelling_and_actual_onepass_marker(self):
        class Trap(dict):
            def __getitem__(self,key):
                if key=='line':raise RuntimeError('Spelling forbidden before ownership')
                return super().__getitem__(key)
        bad=Trap(group='g',page='p',fold=0,source_index=0,locus='x')
        with self.assertRaises(AssertionError):io.validate_frame([bad],{'g':dict(split='val',pages=['p'])},{'g':0},io.ALPHABET)
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as tmp:
            folder=Path(tmp);self.assertTrue(folder.resolve().is_relative_to(io.R));source=folder/'invented.json.gz';raw=gzip.compress(b'{"owned":true}');source.write_bytes(raw);name=source.relative_to(io.R).as_posix();sources={name:hashlib.sha256(raw).hexdigest()};out=(folder/'out').relative_to(io.R).as_posix()
            with patch.object(io,'SOURCES',sources),patch.object(io,'OUT',out):
                reader=io.Reader('producer',dict(sources=sources));self.assertEqual(reader.read(name),{'owned':True})
                with self.assertRaises(PermissionError):reader.read(name)
                with self.assertRaises(FileExistsError):io.Reader('producer',dict(sources=sources))
                with self.assertRaises(PermissionError):io.check(sources)
    def test_independent_resampling_and_strict_direction_rule(self):
        groups=[dict(gain_bits=x,glyphs=7) for x in [-2,0,4,9]];io.near(p.bootstrap(groups,1177000),o.bootstrap(groups,1177000))
        yes=dict(mean=.006,low=.001,high=.01);no=dict(mean=-.006,low=-.01,high=-.001)
        self.assertEqual(p.decision([yes,yes]),'CONTEXT_ADVANTAGE_WITH_HIDDEN_SPACES');self.assertEqual(p.decision([no,no]),'EMISSION_ADVANTAGE_WITH_HIDDEN_SPACES');self.assertEqual(p.decision([yes,no]),'UNRESOLVED_WITH_HIDDEN_SPACES');self.assertEqual(p.decision([{**yes,'mean':.005},yes]),'UNRESOLVED_WITH_HIDDEN_SPACES')

if __name__=='__main__':unittest.main()
