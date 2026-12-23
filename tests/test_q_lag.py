import unittest

from tools import E1245 as study


class QLagTests(unittest.TestCase):
    def test_immediate_and_two_back_are_both_noninitial(self):
        frame = [dict(source_index=i, locus=f'L{i}', page='f20', group='f20', fold=0, line=line)
                 for i, line in enumerate(('y a ay qok k', 'y ay a ok k', 'y ay ay ok k'))]
        for audit in (False, True):
            result = study.prepare(frame, audit)
            target = next(s for s in result['strata'] if s['key'][1:] == (('o', 'k'), 'FOURTH'))
            self.assertEqual(target['counts'],
                             dict(last_r=0, last_m=1, interior_r=1, interior_m=0))
            self.assertEqual(result['support']['variable'], 2)
            self.assertEqual(sum(r['status']=='TOO_EARLY' for r in result['ledger']), 6)
            self.assertFalse(result['support']['passes'])
