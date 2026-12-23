import json
import unittest

from tools import E1246 as study


class QLagNumericTests(unittest.TestCase):
    def test_real_json_transport_and_marginal_corruption(self):
        frame = []
        for i in range(48):
            text = 'y a ay qok k' if i % 2 else 'y ay a ok k'
            group = f'f{20+i//8}'
            frame.append(dict(source_index=i, locus=f'L{i}', page=group, group=group, fold=0, line=text))
        payload = json.loads(json.dumps(study.lag.prepare(frame, False)))
        self.assertTrue(payload['support']['passes'])
        self.assertEqual(study.verify(payload)['strata'], payload['strata'])
        first = next(row for row in payload['ledger'] if row['status']=='DISCORDANT')
        first['q'] = not first['q']
        with self.assertRaises(AssertionError):
            study.verify(payload)
