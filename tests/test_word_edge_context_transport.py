import unittest

import numpy as np

from tools import E1220 as study


class WordEdgeContextTransportTests(unittest.TestCase):
    def test_pair_signs_and_identity(self):
        identity = dict(source_index=2, locus='f1r.1', group='f1', glyphs=7, shifted=2)
        left = dict(identity, gains={'start_minus_end': -.12, 'start_minus_pooled': .07, 'end_minus_pooled': .19})
        reverse = dict(identity, gains={'start_minus_end': -.06, 'start_minus_pooled': .10, 'end_minus_pooled': .16})
        result = study.pair(left, reverse)
        self.assertEqual(set(result), set(identity) | {'gains'})
        self.assertEqual(result['gains']['right_end_minus_start'], .06)
        self.assertEqual(result['gains']['right_end_minus_pooled'], .10)
        self.assertAlmostEqual(result['gains']['interaction'], .06)
        with self.assertRaises(AssertionError):
            study.pair(left, dict(reverse, glyphs=8))

    def test_reverse_words_match_right_targets_and_keep_word_boundaries(self):
        words = [tuple('abcdefghijklmnop'[:size]) for size in (1, 2, 5, 6, 7, 13)]
        expected = [(cell, end, start) for cell, end, start in study.context.reflected(words, True)
                    if study.edge.edge.matched.eligible(end, start) and end != start]
        self.assertEqual(list(study.edge.targets([word[::-1] for word in words], False)), expected)

    def test_training_packet_maps_counts_without_transposition(self):
        ready = dict(excluded=['old'], shifted=10)
        counts = np.arange(4).reshape(2, 2).tolist()
        packet = dict(excluded=['old'], totals={'shifted': 10}, rows=[1],
                      fits={'0': dict(groups=['g'], pooled=[9], counts_end_then_start=counts)})
        model_input = study.mirrored_packet(packet, ready)
        self.assertEqual(model_input['fits']['0']['counts'], counts)
        with self.assertRaises(AssertionError):
            study.mirrored_packet(packet, dict(ready, shifted=9))

    def test_transport_requires_interaction_before_reversal_label(self):
        positive = dict(mean=.02, low=.01, high=.03)
        negative = dict(mean=-.02, low=-.03, high=-.01)
        inconclusive = dict(mean=.02, low=-.01, high=.04)
        view = dict.fromkeys(study.context.MEASURES, positive)
        self.assertEqual(study.decide({'ZL': view, 'IT': view}), 'INTERACTION_TRANSPORT')
        reverse = dict(view, right_end_minus_start=negative)
        self.assertEqual(study.decide({'ZL': reverse, 'IT': reverse}), 'EDGE_REVERSAL_TRANSPORT')
        self.assertEqual(study.decide({'ZL': reverse, 'IT': dict(reverse, interaction=inconclusive)}), 'UNRESOLVED')
