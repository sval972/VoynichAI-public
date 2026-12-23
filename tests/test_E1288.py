from fractions import Fraction
import hashlib
from itertools import permutations
import json
import unittest

from tools import E1288 as study


class PageVariantInventoryTests(unittest.TestCase):
    def test_exact_face_pool_and_archive_reconciliation(self):
        frame = [dict(source_index=i, locus=f'owned.{i}', page=page, group='owned',
                      fold=0, line=line)
                 for i, (page, line) in enumerate((('ownedr', 'aaa aao aaa'),
                                                  ('ownedr', 'ooo ao'),
                                                  ('ownedv', 'ooo ooo ooo')))]
        native, _ = study.base.project(frame, False)
        for line in native:
            events = line.pop('events')
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            line.update(events=len(events), event_sha256=digest)
        old, cases = study.prior.prior.prepare(frame, {'rows': native}, False, lambda: None)
        old['scored'] = [dict(entry, near=near, far=far, target=target,
                              observed=dict(near=study.prior.distance(near, target),
                                            far=study.prior.distance(far, target)),
                              expected={k: [.1, .2, .3] for k in study.prior.LAGS})
                         for entry, far, near, target in cases]
        reference = study.prior.prepare(frame, old, False, lambda: None)
        reference['totals'] = study.prior.totals(reference['rows'])
        a, b = [study.prepare(frame, reference, audit, lambda: None) for audit in (False, True)]
        self.assertEqual(a, b)
        self.assertEqual(a['support']['expanded'], 1)
        self.assertFalse(a['support']['passes'])
        recto, verso = a['rows']
        words = ('aaa', 'aao', 'aaa', 'ooo')
        matches = [sum(a != b for a, b in zip(words[order[0]], words[order[2]])) in (1, 2)
                   for order in permutations(range(len(words)))]
        self.assertEqual(Fraction(recto['page_inventory']), Fraction(sum(matches), len(matches)))
        self.assertEqual(Fraction(recto['page_inventory']), Fraction(1, 2))
        self.assertEqual(recto['inventory'], '2/3')
        self.assertEqual(verso['page_inventory'], '0')
        self.assertEqual(study.totals(a['rows'])['near']['line_minus_page'], '1/6')
        reference['rows'][0]['inventory'] = '1/3'
        with self.assertRaises(AssertionError):
            study.prepare(frame, reference, True, lambda: None)

    def test_signed_probability_units_and_decisions(self):
        rows = [dict(group='a', inventory='3/4', page_inventory='1/2'),
                dict(group='b', inventory='1/4', page_inventory='1/2')]
        a, b = [study.analyze(rows, audit, 0) for audit in (False, True)]
        study.base.near(a, b, 'owned line and page contrasts')
        self.assertEqual(a['bootstrap']['summary']['mean'], 0)
        pos = dict(mean=.04, low=.01, high=.08)
        neg = dict(mean=-.04, low=-.08, high=-.01)
        small = dict(mean=0, low=-.03, high=.03)
        for choice, result in ((pos, 'LINE_CONCENTRATION'), (neg, 'LINE_SEPARATION'),
                               (small, 'WITHIN_PAGE_MARGIN')):
            self.assertEqual(study.decide(dict(ZL=choice, IT=choice)), result)
        self.assertEqual(study.decide(dict(ZL=pos, IT=neg)), 'UNRESOLVED')
        self.assertEqual(study.decide({}), 'UNASSESSABLE_PAGE_INVENTORY_SUPPORT')


if __name__ == '__main__':
    unittest.main()
