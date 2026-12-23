import unittest

from tools import E1242 as study


class HistoricalCoarseningTests(unittest.TestCase):
    def test_off_fold_mapping_and_attestation_collision(self):
        letters = tuple('abcdefghijklmnopqrstuv')
        base = dict(page='p1', fold=1, category='unchanged')
        terms = [dict(base, words=(letters, letters)), dict(base, words=(letters, letters)),
                 dict(base, words=(tuple('aλ'), tuple('aλ'))),
                 dict(base, page='p2', fold=0, words=(tuple('ωωωωωωωω'), tuple('ωωωωωωωω')))]
        expected = {c: i for i, c in enumerate(letters)}
        for audit in (False, True):
            mapping, exact, coarse = study.fold_vocabulary(terms, 0, audit)
            self.assertEqual(mapping, expected)
            self.assertNotIn('ω', mapping)
            query = tuple('aω')
            self.assertEqual(exact[0][query], 0)
            self.assertEqual(coarse[0][study.mapped(query, mapping)], 1)

    def test_primary_is_paired_reduction_on_same_target(self):
        retained = {'dipl': {'collapsed': {'low': .24}, 'attenuation': {'low': -.02, 'high': .04}}}
        self.assertEqual(study.decision(retained), 'HISTORICAL_GAIN_RETAINED')
        retained['dipl']['attenuation'] = {'low': .16, 'high': .23}
        self.assertEqual(study.decision(retained), 'MATERIAL_ATTENUATION')
