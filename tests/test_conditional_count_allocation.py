import unittest,itertools,math,tempfile
from fractions import Fraction as F
from collections import Counter
from pathlib import Path
from unittest.mock import patch
import numpy as np
from src.statistics import conditional_count_allocation as u
from tools import E1171 as io

class AllocationTests(unittest.TestCase):
    def test_exact_law_and_moments(self):
        for N,S in [(2,0),(2,3),(3,5),(3,6)]:
            counts=Counter(tuple(Counter(labels)[i] for i in range(N)) for labels in itertools.product(range(N),repeat=S))
            self.assertEqual(sum(counts.values()),N**S)
            for xs,n in counts.items():
                p=F(math.factorial(S),N**S*math.prod(math.factorial(x) for x in xs));self.assertEqual(p,F(n,N**S))
                self.assertEqual(u.residual(xs),u.residual(xs,True))
            if S:self.assertEqual(sum((F(n,N**S)*u.residual(xs) for xs,n in counts.items()),F(0)),0)
            limited={xs:n for xs,n in counts.items() if max(xs)<=3};mass=sum(limited.values())
            if mass:self.assertEqual(sum(F(n,mass) for n in limited.values()),1)
    def test_seeded_draw_and_capping(self):
        a=np.random.Generator(np.random.PCG64(71));b=np.random.Generator(np.random.PCG64(71));rejected=0
        for _ in range(200):
            x,rej=u.draw(3,5,a,cap=2);y,r2=u.draw(3,5,b,True,cap=2);self.assertEqual((x,rej),(y,r2));rejected+=len(rej)
            self.assertEqual(sum(x),5);self.assertLessEqual(max(x),2);self.assertTrue(all(max(r)>2 for r in rej))
        self.assertGreater(rejected,0);self.assertEqual(a.bit_generator.state,b.bit_generator.state)
        class AlwaysOne:
            def integers(self,*args,**kwargs):return np.zeros(kwargs['size'],dtype=np.int64)
        with self.assertRaises(RuntimeError):u.draw(3,5,AlwaysOne(),cap=2,attempt_cap=3)
    def test_balance_burst_and_degenerates(self):
        self.assertEqual(u.residual([3,3,3]),-1);self.assertEqual(u.residual([9,0,0]),8)
        self.assertEqual(u.residual([0,0]),0);self.assertEqual(u.residual([61]),0)
        self.assertEqual(u.statistic([[3,3,3],[0,0],[61]]),F(-1,3))
        self.assertEqual(u.statistic([[3,3,3],[0,0],[61]]),u.statistic([[3,3,3],[0,0],[61]],True))
    def test_quantile_threshold_and_joint_rule(self):
        refs=[F(-1,10),F(0),F(1,10)];self.assertEqual(u.quantile(refs,F(1,40)),F(-19,200))
        self.assertEqual(u.compare(F(-1,5),refs)['flag'],'UNDER');self.assertEqual(u.compare(F(1,5),refs)['flag'],'OVER')
        self.assertEqual(u.compare(F(19,100),refs)['flag'],'NOT_FLAGGED')
        a=dict(comparison=dict(flag='UNDER'));b=dict(comparison=dict(flag='NOT_FLAGGED'))
        self.assertEqual(u.decision(dict(a=a,b=a)),'SAME_DIRECTION_ALLOCATION_MISMATCH');self.assertEqual(u.decision(dict(a=a,b=b)),'NO_SAME_DIRECTION_ALLOCATION_MISMATCH')
    def test_support_and_group_identity(self):
        gs=[dict(group=str(i),N=10,S=20,nondegenerate=True) for i in range(20)];self.assertTrue(u.support(gs)['ready']);gs[0]['nondegenerate']=False;self.assertFalse(u.support(gs)['ready'])
        rr=[dict(group='f1',source_index=i,fold=0,K=3+i) for i in range(3)];self.assertEqual(u.groups(rr)[0]['observed'],[0,1,2]);rr[-1]['fold']=1
        with self.assertRaises(AssertionError):u.groups(rr)
    def test_project_and_real_authorization(self):
        with self.assertRaises(AssertionError):io.project(dict(rows=[dict(group='f1',page='f1r',K=3,analysis_role='train')]),dict(f1=dict(split='val',pages=['f1r'])),'ZL_EVA')
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as folder:
            with patch.object(io,'R',Path(folder)):
                io.write('sample.json',dict(a=3));self.assertEqual(io.load('sample.json'),dict(a=3))
                with self.assertRaises(FileExistsError):io.write('sample.json',{})
                io.write(io.REG,dict(bindings={'sample.json':io.sha('sample.json')},sources={v:list(s) for v,s in io.SOURCES.items()},passes_per_file=dict(producer=1,auditor=1)));self.assertTrue(io.authorize())
                with self.assertRaises(FileNotFoundError):io.source('producer','ZL_EVA')
                with self.assertRaises(FileExistsError):io.source('producer','ZL_EVA')

if __name__=='__main__':unittest.main()
