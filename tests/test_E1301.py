import hashlib
import json
import unittest

from tools import E1301 as study


class IntermediateOrderTests(unittest.TestCase):
    def test_first_donor_line_excluded_and_pools_matched(self):
        donor = (0, 0, 0)
        rows = [(line, bytes([index]), str(line), index, word)
                for line, index, word in [(1, 0, (1, 1, 1)), (2, 1, (2, 2, 2)),
                                           (3, 2, donor), (3, 3, (2, 0, 0)),
                                           (4, 4, (1, 0, 0)), (5, 5, (0, 1, 0)), (7, 6, donor)]]
        first, sizes, (before, after) = study.order_pools(rows, donor)
        self.assertEqual(first, 3)
        self.assertEqual(sizes, [2, 3])
        self.assertEqual([r[0] for r in before], [2, 1])
        self.assertEqual([r[0] for r in after], [4, 5])

    def test_complete_owned_geometry_and_bridge_direction(self):
        lines = ('yyy ooo', 'aaa aaa', 'oaa ooo', 'aaa yyy', 'ooo aao', 'ooo ooa')
        frame = [dict(source_index=i*10, locus=f'f0r.{i}', page='f0r', group='f0', fold=0, line=line)
                 for i, line in enumerate(lines, 1)]
        geom = [dict({k: row[k] for k in study.faces.flank.geometry.IDENTITY}, analysis_role='train',
                     predecessor_locus='f0r.5' if i == 6 else None)
                for i, row in enumerate(frame, 1)]
        rows, _ = study.base.project(frame, False)
        for row in rows:
            events = row.pop('events')
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            row.update(events=len(events), event_sha256=digest)
        aged = {'rows': rows}
        split, folds = {'f0': dict(split='train', pages=['f0r'])}, {'f0': 0}
        old, cases = study.prior.prior.prepare(frame, geom, aged, split, folds, 1, False, lambda: None)
        two = dict(targets=1, groups=1)
        bridge, _ = study.prior.prepare(old, cases, two, lambda: None)
        support = dict(E1290=old['support'], E1299=dict(observed_matches=dict(two=two)), E1300=bridge['support'])
        a, b = [study.prepare(frame, geom, aged, split, folds, 1, support, audit, lambda: None)
                for audit in (False, True)]
        self.assertEqual(a, b)
        result, _ = a
        self.assertEqual(result['support']['discordant'], 1)
        row, = result['eligible']
        self.assertEqual(row['first_donor_line'], 2)
        self.assertEqual(row['matched_size'], 2)
        self.assertEqual(row['ordered_flags'], dict(before=False, after=True))
        self.assertFalse(result['support']['passes'])

    def test_frozen_direction_decision(self):
        self.assertEqual(study.decide({}), 'UNASSESSABLE_INTERMEDIATE_ORDER_SUPPORT')
        for vals, label in (((.03, .01, .05), 'AFTER_ADVANTAGE'),
                            ((-.03, -.05, -.01), 'BEFORE_ADVANTAGE'),
                            ((0., -.01, .01), 'WITHIN_ORDER_MARGIN')):
            row = dict(after_minus_before=dict(zip(('mean', 'low', 'high'), vals)))
            self.assertEqual(study.decide(dict(ZL=row, IT=row)), label)


if __name__ == '__main__':
    unittest.main()
