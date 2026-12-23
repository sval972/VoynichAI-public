import hashlib
from itertools import product
import json
from math import fsum, log2
import unittest

import numpy as np

from tools import E1289 as study


class EarlierLineVariantTests(unittest.TestCase):
    def test_scoring_against_exact_normalization(self):
        donor_words = [(0, 1, 0), (0, 1, 0), (1, 0, 1)]
        universe = list(product(range(2), repeat=3))
        p = {word: (i+1)/36 for i, word in enumerate(universe)}

        def hit(a, b):
            return sum(x != y for x, y in zip(a, b)) in (1, 2)

        tilted = {w: p[w]*(1+sum(hit(w, d) for d in donor_words)/3) for w in universe}
        z = fsum(tilted.values())
        self.assertAlmostEqual(fsum(q/z for q in tilted.values()), 1.)
        for audit in (False, True):
            for word in universe:
                row = study.score(word, donor_words, lambda d: fsum(p[w] for w in p if hit(w, d)), audit)
                self.assertAlmostEqual(row['gain'], log2(tilted[word]/z/p[word]))

    def test_link_checks_and_archive_reconstruction(self):
        frame = [dict(source_index=i, locus=f'f0r.{i}', page='f0r', group='f0',
                      fold=0, line=line)
                 for i, line in enumerate(('aaa aoa', 'aao aoa', 'aaa aao', 'aaa aoa'), 1)]
        native, _ = study.base.project(frame, False)
        for line in native:
            events = line.pop('events')
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            line.update(events=len(events), event_sha256=digest)
        prepared = [study.prepare(frame, {'rows': native}, audit, lambda: None) for audit in (False, True)]
        self.assertEqual(*prepared)
        result, cases = prepared[0]
        self.assertEqual(result['triples'], [[1, 2, 3], [2, 3, 4]])
        self.assertEqual(result['support']['cases'], 2)
        self.assertFalse(result['support']['passes'])
        entry, word, context, near, far = cases[0]
        self.assertEqual(entry['donor_lines'], [1, 2])
        self.assertEqual((word, context), (tuple('aao'), 'a'))
        self.assertEqual((near[0], far[0]), (tuple('aao'), tuple('aaa')))
        self.assertEqual(len(list(study.links(frame[1:], frame))), 1)
        duplicate = dict(frame[1], locus='f0r.02', source_index=99)
        self.assertEqual(list(study.links(frame, [*frame, duplicate])), [])
        later = dict(frame[2], source_index=7)
        self.assertEqual(list(study.links([*frame[:2], later], [*frame[:2], later])), [])
        self.assertFalse(study.different([1, 2], [1, 2, 1, 2]))

    def test_native_model_shapes_and_relative_scores(self):
        v = len(study.base.UNITS)
        shape = (v+1, v+1, v)
        tables = np.full((3, *shape), 1/v).tolist()
        visits = np.zeros(shape, dtype=int).tolist()
        original = {'folds': {str(i): dict(groups=[], visits=visits, stops=visits, tables=tables) for i in range(5)}}
        counts = np.zeros((len(study.spaces.position.AGES), v, v, v), dtype=int).tolist()
        aged = {'fits': {str(i): dict(groups=[], counts=counts) for i in range(5)}}
        cases = [(dict(fold=0, group='owned', length=3), tuple('aaa'), 'o',
                  [tuple('aao')], [tuple('aaa')])]
        a, b = {}, {}
        study.evaluate(a, cases, original, aged, False, 0, lambda: None)
        study.evaluate(b, cases, original, aged, True, 0, lambda: None)
        study.base.near(a, b, 'owned score')
        self.assertAlmostEqual(a['contrasts']['near_far']['bootstrap']['summary']['mean'], 1.)

    def test_decision(self):
        pos = dict(mean=.02, low=.001, high=.05)
        neg = dict(mean=-.02, low=-.05, high=-.001)
        choices = (
            (dict(near_far=pos, near_base=pos, far_base=pos), 'NEAR_EARLIER_LINE_ADVANTAGE'),
            (dict(near_far=neg, near_base=pos, far_base=pos), 'FAR_EARLIER_LINE_ADVANTAGE'),
            (dict(near_far=pos, near_base=neg, far_base=neg), 'BASE_EARLIER_LINE_ADVANTAGE'),
        )
        for data, result in choices:
            self.assertEqual(study.decide(dict(ZL=data, IT=data)), result)
        self.assertEqual(study.decide(dict(ZL=choices[0][0], IT=choices[1][0])), 'UNRESOLVED')
        self.assertEqual(study.decide({}), 'UNASSESSABLE_EARLIER_LINE_SUPPORT')


if __name__ == '__main__':
    unittest.main()
