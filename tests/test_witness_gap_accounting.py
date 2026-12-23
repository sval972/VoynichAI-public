import unittest,tempfile,copy
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from unittest.mock import patch
from src.statistics import witness_gap_accounting as u
from tools import E1167_io as io

def table(entries):
    counts=Counter(g for _,g,_ in entries);G=len(counts)
    return [dict(source_index=i,locus=l,page=g+'r',group=g,fold=0,analysis_role='train',observed_D=F(v),reference_mean_D=F(0),residual=F(v),weight=F(1,G*counts[g])) for i,(l,g,v) in enumerate(entries)]

def m(first):return dict(K=3,N=8,first=first,last=2,interior_total=6-first,numerator=2*first-6,denominator=1)

class TestAccounting(unittest.TestCase):
    def test_same_values_different_opportunity_weights(self):
        a=table([('x','g0',2),('y','g1',4)]);b=table([('x','g0',2),('y','g1',4),('z','g1',0)])
        x=u.decompose(a,b);self.assertEqual(x,u.decompose(a,b,True));self.assertEqual(x['delta_ZL_minus_IT'],1)
        self.assertEqual(x['components'],dict(same_locus_value=0,shared_weight=1,ZL_only=0,IT_only=0))

    def test_different_values_same_weights(self):
        a=table([('x','g0',2),('y','g1',4)]);b=table([('x','g0',1),('y','g1',1)])
        x=u.decompose(a,b);self.assertEqual(x,u.decompose(a,b,True));self.assertEqual(x['delta_ZL_minus_IT'],2)
        self.assertEqual(x['components']['same_locus_value'],2);self.assertEqual(x['components']['shared_weight'],0)

    def test_unmatched_missing_not_imputed_and_cancellation(self):
        x=u.decompose(table([('a','g',2)]),table([('b','g',3)]));self.assertEqual(x['delta_ZL_minus_IT'],-1)
        self.assertEqual(x['components']['ZL_only'],2);self.assertEqual(x['components']['IT_only'],-3)
        self.assertIsNone(x['ledger'][0]['IT']);self.assertIsNone(x['ledger'][1]['ZL'])
        self.assertEqual(x['signed_delta_shares']['ZL_only'],-2);self.assertEqual(x['absolute_component_shares']['IT_only'],F(3,5))
        z=u.decompose(table([('a','g',2)]),table([('a','g',2)]));self.assertEqual(z['identity_residual'],0)
        self.assertTrue(all(v is None for v in z['absolute_component_shares'].values()));self.assertTrue(all(v is None for v in z['signed_delta_shares'].values()))

    def test_mean_39_pair_difference_and_group_linearity(self):
        row=dict(source_index=1,locus='gr.1',page='gr',group='g',fold=0)
        observed=[dict(**row,observed=m(4))];samples=dict(rows=[dict(**row,samples=[m(2)]*20+[m(4)]*19)])
        frame=u.validate(samples,observed,{'g':dict(split='train',pages=['gr'])});a=u.calculate(frame);self.assertEqual(a,u.calculate(frame,True))
        self.assertEqual(a[0]['reference_mean_D'],F(-2,39));self.assertEqual(a[0]['residual'],F(80,39))
        self.assertEqual(u.source_summary(a),u.source_summary(a,True))

    def test_stat_role_identity_and_match_barriers(self):
        row=dict(source_index=1,locus='gr.1',page='gr',group='g',fold=0);o=[dict(**row,observed=m(4))];s=dict(rows=[dict(**row,samples=[m(2)]*39)])
        with self.assertRaises(AssertionError):u.validate(s,o,{'g':dict(split='validation',pages=['gr'])})
        bad=copy.deepcopy(s);bad['rows'][0]['samples'][0]['N']=9
        with self.assertRaises(AssertionError):u.validate(bad,o,{'g':dict(split='train',pages=['gr'])})
        bad=copy.deepcopy(s);bad['rows'][0]['samples'].pop()
        with self.assertRaises(AssertionError):u.validate(bad,o,{'g':dict(split='train',pages=['gr'])})
        a=table([('x','g0',2)]);b=table([('x','g1',2)])
        with self.assertRaises(AssertionError):u.readiness(a,b)

    def test_exact_source_pass_and_role_scope(self):
        reader=object.__new__(io.Reader);reader.reg=dict(sources=io.SOURCES);reader.seen=set(io.SOURCES)
        with patch.object(Path,'read_bytes',side_effect=AssertionError('No source I/O')):
            for path in [next(iter(io.SOURCES)),'results/E1111/v1/ZL_EVA/occurrences.jsonl.gz']:
                with self.assertRaises(PermissionError):reader.read(path)
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.Reader(rel,'producer',dict(sources=io.SOURCES))
            with self.assertRaises(FileExistsError):io.Reader(rel,'producer',dict(sources=io.SOURCES))
            with self.assertRaises(PermissionError):io.Reader(rel,'third',dict(sources=io.SOURCES))
