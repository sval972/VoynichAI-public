import unittest,copy,tempfile
from pathlib import Path
from unittest.mock import patch
from src.statistics import uncertain_local_position as u
from tools import E1168_io as io

def fixture():
    groups={f'g{i}':i%5 for i in range(41)};scope=dict(group_folds=groups,fit_groups={str(f):[] for f in range(5)});split={g:dict(split='train',pages=[g+'r']) for g in groups};selected=[]
    for i in range(525):
        g=f'g{i%41}';selected.append(dict(locus=f'{g}r.{i}',page=g+'r',group=g,fold=groups[g],policies={u.POLICIES[0]:dict(source_index=i,tokens=['aa','aa','aa','aa']),u.POLICIES[1]:dict(source_index=10000+i,tokens=['aaaa','aa','aa'])}))
    excluded=[dict(locus=f'g0r.excluded_{i}',group='g0',reason='IDENTICAL_TOKENIZATION' if i<682 else 'GROUP_OUTSIDE_ORIGINAL_QUERY_FRAME') for i in range(686)]
    return dict(selected=selected,excluded=excluded),scope,split

class TestUncertainPosition(unittest.TestCase):
    def test_independent_projection_pair_streams_and_exclusions(self):
        packet,scope,split=fixture();a=u.project(packet,scope,split);self.assertEqual(a,u.project(packet,scope,split,True));self.assertTrue(a['readiness']['ready'])
        self.assertEqual(len(a['excluded']),686);self.assertEqual(a['rows'][u.POLICIES[0]][0]['line'],'aa aa aa aa');self.assertEqual(a['rows'][u.POLICIES[1]][0]['line'],'aaaa aa aa')
        self.assertEqual(a['rows'][u.POLICIES[0]][0]['glyphs'],8)

    def test_changed_stream_role_missing_policy_and_duplicate(self):
        packet,scope,split=fixture()
        bad=copy.deepcopy(packet);bad['selected'][0]['policies'][u.POLICIES[0]]['tokens'][0]='ab'
        with self.assertRaises(AssertionError):u.project(bad,scope,split)
        bad=copy.deepcopy(packet);del bad['selected'][0]['policies'][u.POLICIES[1]]
        with self.assertRaises(ValueError):u.project(bad,scope,split)
        bad=copy.deepcopy(packet);bad['selected'].append(copy.deepcopy(bad['selected'][0]))
        with self.assertRaises(ValueError):u.project(bad,scope,split)
        split['g0']['split']='validation'
        with self.assertRaises(ValueError):u.project(packet,scope,split)

    def test_complete_original_population_gate(self):
        packet,scope,split=fixture();extra=copy.deepcopy(packet['selected'][0]);extra['locus']='g0r.9999'
        for i,p in enumerate(u.POLICIES):extra['policies'][p]['source_index']=9999+10000*i
        packet['selected'].append(extra);self.assertFalse(u.project(packet,scope,split)['readiness']['ready'])
        packet,scope,split=fixture();packet['excluded'].pop();self.assertFalse(u.project(packet,scope,split)['readiness']['ready'])

    def test_two_policy_conjunction_and_seed_bounds(self):
        yes=[dict(policy=p,flag='UNDER') for p in u.POLICIES];self.assertEqual(u.decision(yes),'GAP_POLICY_ROBUST_POSITION_MISMATCH_UNDER')
        no=copy.deepcopy(yes);no[1]['flag']='NOT_FLAGGED_BY_THIS_CHECK';self.assertEqual(u.decision(no),'NO_ROBUST_BOTH_POLICY_POSITION_MISMATCH')
        self.assertEqual(len({u.seed(p,f,r) for p in range(2) for f in range(5) for r in range(39)}),390)
        with self.assertRaises(AssertionError):u.seed(0,0,39)

    def test_exact_source_exclusive_pass(self):
        reg=dict(sources={io.SOURCE:io.HASH})
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.marker(rel,'producer',reg)
            with patch.object(Path,'read_bytes',side_effect=AssertionError('No source I/O')):
                with self.assertRaises(FileExistsError):io.source(rel,'producer',reg)
                with self.assertRaises(PermissionError):io.source(rel,'third',reg)
