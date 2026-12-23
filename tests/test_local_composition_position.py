import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from fractions import Fraction as F
from src.statistics import local_composition_position as u
from tools import E1166_io as io

class TestPosition(unittest.TestCase):
    def test_same_typeclass_variable_D_and_formulas(self):
        a='aaaa aa aa';b='aa aaaa aa'
        self.assertEqual(u.transitions(a),u.transitions(b));self.assertEqual(u.transitions(a),u.transitions(a,True))
        self.assertEqual(u.validate(a,b),u.validate(a,b,True))
        self.assertEqual(u.measure(a)['numerator'],2);self.assertEqual(u.measure(b)['numerator'],-2)
        for line in (a,b,'abc d ef ghijk'):
            self.assertEqual(u.measure(line),u.measure(line,True));m=u.measure(line)
            self.assertEqual(F(m['numerator'],m['denominator']),F((m['K']-1)*m['first']+m['last']-m['N'],m['K']-2))

    def test_support_requires_Dvariation_groups_and_all_samples(self):
        constant=dict(group='g',samples=[u.measure('aa bb cc')]*39)
        self.assertFalse(u.support([constant]*100)['ready'])
        rows=[dict(group=f'g{i%10}',samples=[u.measure('aaaa aa aa')]+[u.measure('aa aaaa aa')]*38) for i in range(100)]
        self.assertTrue(u.support(rows)['ready']);self.assertEqual(u.support(rows)['variable_D_lines'],100)
        self.assertFalse(u.support([dict(r,group='g') for r in rows])['ready'])

    def test_exact_equal_group_aggregation_and_singleton(self):
        rows=[dict(group='g0',observed=u.measure('aaaa aa aa')),dict(group='g0',observed=u.measure('aa aaaa aa')),dict(group='g1',observed=u.measure('aaaa aa aa'))]
        a=u.aggregate(rows);self.assertEqual(a,u.aggregate(rows,audit=True));self.assertEqual(a['D'],1.)
        self.assertEqual(a['groups'][1]['lines'],1)

    def test_envelope_conjunction_and_opposed_fixtures(self):
        null=[dict(D=0.)]*39;obs=dict(D=.2);a=u.compare(obs,null);self.assertEqual(a,u.compare(obs,null,True));self.assertEqual(a['flag'],'UNDER')
        self.assertEqual(u.compare(dict(D=.1),null)['flag'],'NOT_FLAGGED_BY_THIS_CHECK')
        b=u.compare(dict(D=-.2),null);self.assertEqual(b['flag'],'OVER')
        self.assertEqual(u.decision([a,a]),'LOCAL_COMPOSITION_POSITION_MISMATCH_UNDER')
        self.assertEqual(u.decision([a,b]),'NO_SAME_DIRECTION_POSITION_MISMATCH')

    def test_class_NKfirst_and_role_barriers(self):
        original='aaaa aa aa'
        for bad in ('aaaa aa','aaaa aa ab','baaa aa aa','aaaa aaaa aa'):
            for audit in (False,True):
                with self.assertRaises(AssertionError):u.validate(original,bad,audit)
        row=dict(group='g',page='gr',source_index=1,fold=0,locus='gr.1',line=original,K=3,glyphs=8)
        u.admit(row,{'g':dict(split='train',pages=['gr'])})
        with self.assertRaises(AssertionError):u.admit(row,{'g':dict(split='validation',pages=['gr'])})

    def test_new_source_and_exclusive_phase(self):
        reader=object.__new__(io.Reader);reader.reg=dict(sources={'x':'h'});reader.seen={'x'}
        with patch.object(Path,'read_bytes',side_effect=AssertionError('No source I/O')):
            for path in ('x','results/E1111/v1/ZL_EVA/occurrences.jsonl.gz'):
                with self.assertRaises(PermissionError):reader.read(path)
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.Reader(rel,'producer',{})
            with self.assertRaises(FileExistsError):io.Reader(rel,'producer',{})
            with self.assertRaises(PermissionError):io.Reader(rel,'third',{})
