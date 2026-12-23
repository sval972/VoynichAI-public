import unittest,itertools,math,copy
from fractions import Fraction as F
from src.statistics import count_hidden as p
from tools import E1180_oracle as o
from src.statistics.continuous_line import ContinuousLine,render
from src.statistics.eligible_line import FrozenRows
from src.statistics.emission_main_effect import TiltRows
from src.statistics.productive_q_words import EOS
from tools.E1124_line_oracle import LineOracle
from tools.E1149_oracle import TiltOracle

class CountHiddenTests(unittest.TestCase):
    def test_boundary_and_all_masks_with_independent_rational_products(self):
        snap=ContinuousLine(['aa b ab','b aa b','ba ab'],('a','b')).lm.snapshot();bias=dict(bias_exact={'a':'7/6','b':'3/2',' ':'5/4',EOS:'1'})
        for law,ref,b in [(FrozenRows(snap),LineOracle(snap),None),(TiltRows(snap,bias),TiltOracle(snap,bias),bias)]:
            k=p.boundary(law,128);ko=o.boundary(snap,b,128)
            for name in ('e0','r0','end','B','count_logs'):
                import numpy as np
                a=k[name][1:] if name=='count_logs' else k[name];z=ko[name][1:] if name=='count_logs' else ko[name]
                self.assertLess(float(np.max(np.abs(np.asarray(a)-np.asarray(z)))),1e-10)
            left,right=p.Projector(law,k),o.Projector(ref,ko)
            for n in range(2,6):
                for letters in itertools.product('ab',repeat=n):
                    G=''.join(letters);a,b=left.line(G),right.line(G)
                    for t in range(n):
                        exact=F(0)
                        for cuts in itertools.combinations(range(1,n),t):
                            tail=render(G,cuts);q=F.from_float(k['r0'][k['glyphs'].index(G[0])]);h=(' ',G[0])
                            for u in [*tail[1:],EOS]:q*=ref.row(h)[u];h=(h[-1],u)
                            exact+=q
                        self.assertAlmostEqual(a['raw_count_coefficients_log'][t],math.log(float(exact)),places=10)
                        self.assertAlmostEqual(a['raw_count_coefficients_log'][t],b['raw_count_coefficients_log'][t],places=10)
                    self.assertEqual(len(a['log_poisson_excess_coefficients']),n-1)
            # Counts beyond the historical query cap are actually evaluated.
            a=left.line('ab'*40);b=right.line('ab'*40)
            self.assertEqual(a['max_compatible_K'],81)
            for x,y in zip(a['conditional_logs_K3_to_nplus1'],b['conditional_logs_K3_to_nplus1']):self.assertAlmostEqual(x,y,places=9)

    def test_gamma_polynomials_exact_shared_count_enumeration(self):
        def likelihood(n,K):
            m=K-1
            return F(math.comb(m,n-m),2**(m+n)) if m<=n<=2*m else F(0)
        beta=F(4,3);mu=F(2)/beta
        for lengths in [(2,),(4,),(3,4),(5,3,4)]:
            lines=[[math.log(float(likelihood(n,k)))-math.lgamma(k-2) if likelihood(n,k) else -math.inf for k in range(3,n+2)] for n in lengths]
            exact=F(0)
            for ks in itertools.product(*(range(3,n+2) for n in lengths)):
                xs=[k-3 for k in ks];S=sum(xs);r=F(math.factorial(S+1))*beta**2/(beta+len(lengths))**(S+2)
                for x,n,k in zip(xs,lengths,ks):r*=likelihood(n,k)/math.factorial(x)
                exact+=r
            for engine in (p,o):
                got=engine.group_component(lines,mu);self.assertAlmostEqual(got['log_probability'],math.log(float(exact)),places=12)
                self.assertEqual(got['maximum_total_excess'],sum(n-2 for n in lengths))
                self.assertAlmostEqual(got['log_probability'],engine.group_component(lines[::-1],mu)['log_probability'],places=12)
        shared=p.group_component(lines,mu)['log_probability'];independent=sum(p.group_component([x],mu)['log_probability'] for x in lines)
        self.assertGreater(abs(shared-independent),.01)

    def test_memoryless_count_law_beyond_64(self):
        from tools.E1177_owned import snapshot
        law=FrozenRows(snapshot(0,('a','b')));k=p.boundary(law,300);r=law.row((' ',law.glyphs[0]));stop=float(r[EOS]/(r[' ']+r[EOS]))
        for K in range(1,301):self.assertAlmostEqual(k['count_logs'][K],math.log(stop)+(K-1)*math.log1p(-stop),places=10)

    def test_hidden_count_projection_and_scope_barriers(self):
        import tempfile,gzip,hashlib
        from pathlib import Path
        from unittest.mock import patch
        from tools import E1180_io as io
        r=dict(source_index=0,locus='OWNED',page='p',group='g',fold=0,line='q a ba',K=3,glyphs=4)
        s={**r,'line':'rrrr ab a','K':3,'glyphs':7};t={**r,'line':'q a b a','K':4,'glyphs':4}
        self.assertEqual(io.project([r]),io.project([s]));self.assertEqual(io.project([r]),io.project([t]));self.assertNotIn('K',io.project([r])[0])
        class Trap(dict):
            def __getitem__(self,k):
                if k=='line':raise RuntimeError('Spelling accessed before eligibility')
                return super().__getitem__(k)
        with self.assertRaises(AssertionError):io.validate_frame([Trap(group='g',page='p')],{'g':dict(split='validation',pages=['p'])},{},io.ALPHABET)
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            folder=Path(d);self.assertTrue(folder.resolve().is_relative_to(io.R));path=folder/'owned.gz';raw=gzip.compress(b'{"owned":true}');path.write_bytes(raw);name=path.relative_to(io.R).as_posix();sources={name:hashlib.sha256(raw).hexdigest()}
            with patch.object(io,'BASE',(folder/'out').relative_to(io.R).as_posix()):
                reader=io.Reader('source','producer',dict(sources=sources));self.assertEqual(reader.read(name),{'owned':True})
                with self.assertRaises(PermissionError):reader.read(name)
                with self.assertRaises(FileExistsError):io.Reader('source','producer',dict(sources=sources))
                with self.assertRaises(PermissionError):reader.read(io.MODEL)
        with self.assertRaises(PermissionError):io.check(io.ORIGINAL)

if __name__=='__main__':unittest.main()
