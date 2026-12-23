import unittest,itertools,math,tempfile
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
from src.statistics import prefix_count_separability as u
from tools import E1163_io as io

def page(k,l,name='p',group='g'):
    return dict(page=name,group=group,fold=0,source_indices=list(range(len(k))),K=k,L=l)

class TestSeparability(unittest.TestCase):
    def test_exhaustive_moments_extrema_duplicates(self):
        ps=[page([3,5,6],[2,2,7]),page([3,8],[1,4],'q')];a=u.properties(ps);self.assertEqual(a,u.properties(ps,True))
        scores=[]
        for ix in itertools.product(itertools.permutations(range(3)),itertools.permutations(range(2))):
            p=u.permutation_score(ps,ix,a['scale']);self.assertEqual(p,u.permutation_score(ps,ix,a['scale'],True));scores.append(p)
        self.assertEqual(sum(scores),0)
        self.assertEqual(Fraction(sum(x*x for x in scores),len(scores)),Fraction(**a['reference_variance_C']))
        self.assertEqual([min(scores),max(scores)],a['attainable_C'])
        k,l=ps[0]['K'],ps[0]['L'];pair=sum((k[i]-k[j])*(l[i]-l[j]) for i in range(3) for j in range(i+1,3))
        self.assertEqual(Fraction(pair,3),u.independent_covariance(k,l))

    def test_mutability_singleton_and_zero(self):
        p=[page([3,3],[1,2]),page([3,4],[1,1],'q'),page([3],[2],'r')]
        self.assertFalse(u.readiness(p)['ready']);self.assertEqual(u.readiness(p)['mutable_lines'],0)
        good=[page([3,4]*5,[1,2]*5,f'p{i}',f'g{i}') for i in range(10)]
        self.assertTrue(u.readiness(good)['ready']);self.assertEqual(u.properties(good)['r'],1.)
        self.assertEqual(u.properties(good+p),u.properties(good+p,True))

    def test_opposed_independence_capacity_controls(self):
        balanced=page([3,3,5,5],[1,2,1,2]);self.assertEqual(u.properties([balanced])['C'],0)
        # Exact length-1/2 fair renewal paths, stop once integer sum reaches8.
        paths=[]
        def walk(xs):
            if sum(xs)>=8:paths.append(xs);return
            for x in (1,2):walk(xs+[x])
        walk([]);weighted=[]
        for xs in paths:weighted.extend([(len(xs),xs[1])]*(2**(8-len(xs))))
        k,l=map(list,zip(*weighted));self.assertEqual(len(weighted),256)
        self.assertLess(u.properties([page(k,l)])['r'],-.10)

    def test_rank_ties_and_conjunction(self):
        self.assertEqual(u.rank(0,[0,1,-1]),1.)
        self.assertEqual(u.rank(5,[1,2,3]),.25)
        a=dict(r=-.10,p_two_sided=.05);self.assertEqual(u.decision([a,a]),'NEGATIVE_PREFIX_COUNT_ASSOCIATION')
        self.assertEqual(u.decision([a,dict(r=-.099,p_two_sided=.001)]),'NO_ROBUST_PREFIX_COUNT_DEPARTURE')
        self.assertEqual(u.decision([dict(r=.10,p_two_sided=.05)]*2),'POSITIVE_PREFIX_COUNT_ASSOCIATION')

    def test_replay_and_independent_reference(self):
        ps=[page([3,6,7],[1,3,2]),page([8],[4],'q')]
        self.assertEqual(u.reference(ps,4),u.reference(ps,4,True))

    def test_source_and_phase_refused_before_io(self):
        with patch.object(Path,'read_bytes',side_effect=AssertionError('No source I/O')):
            with self.assertRaises(PermissionError):io.source('unused','producer','STA',dict(sources={}))
            with self.assertRaises(PermissionError):io.source('unused','third','ZL_EVA',dict(sources={p:h for p,h in io.SOURCES.values()}))

    def test_exclusive_source_marker(self):
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.write(f'{rel}/producer_ZL_EVA_source_started.json',{})
            with patch.object(Path,'read_bytes',side_effect=AssertionError('No second source I/O')):
                with self.assertRaises(FileExistsError):io.source(rel,'producer','ZL_EVA',dict(sources={p:h for p,h in io.SOURCES.values()}))

    def test_projection_role_length_identity_barriers(self):
        # Build complete invented schema: no manuscript read, exact frozen shape.
        rows=[];split={};fits={'ZL_EVA':{str(f):[] for f in range(5)}}
        for i in range(682):
            g=f'g{i%43}';split[g]=dict(split='train',pages=[g+'r'])
            rows.append(dict(source_index=i,locus=f'<{i}>',page=g+'r',group=g,fold=i%5,analysis_role='train',actual_glyphs_or_firstword_supplied=False,K=3,lengths=[1,2],observed_words=2,source_path=f'results/E1150/v1/ZL_EVA/prediction_{i}.json.gz',source_sha256='a'*64))
        self.assertEqual(len(u.project(dict(rows=rows),split,fits,'ZL_EVA')),682)
        for key,val in [('analysis_role','val'),('lengths',[1]),('K',2),('actual_glyphs_or_firstword_supplied',True),('source_sha256','x'*64)]:
            old=rows[0][key];rows[0][key]=val
            with self.assertRaises(AssertionError):u.project(dict(rows=rows),split,fits,'ZL_EVA')
            rows[0][key]=old
