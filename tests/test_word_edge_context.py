import unittest

from tools import E1219 as study


class WordEdgeContextTests(unittest.TestCase):
    def test_reflection_preserves_target_indices_and_uses_following_glyphs(self):
        for length in range(1, 17):
            word = tuple('abcdefghijklmnop'[:length])
            right = list(study.reflected([word], False))
            self.assertEqual(right, list(study.reflected([word], True)))
            expected = [(word[i], i + 1, length - i) for i in range(length)
                        if study.edge.matched.eligible(i + 1, length - i)]
            observed = [(cell[2], start, end) for cell, end, start in reversed(right)
                        if study.edge.matched.eligible(start, end)]
            self.assertEqual(observed, expected)
            for cell, _, start in right:
                self.assertEqual(cell, (word[start + 1], word[start], word[start - 1]))

    def test_context_stays_inside_words_and_short_words_give_no_rows(self):
        words = [('a', 'b'), ('c', 'd', 'e'), ('f',)]
        for audit in (False, True):
            self.assertEqual(list(study.reflected(words, audit)), [(('e', 'd', 'c'), 3, 1)])

    def test_native_names_and_interaction_sign_after_reflection(self):
        left = dict(gains={'start_minus_end': -.1, 'end_minus_pooled': .2, 'start_minus_pooled': .1})
        right = dict(gains={'grouped_minus_literal': -.3, 'grouped_minus_pooled': .1, 'literal_minus_pooled': .4})
        result = study.line_scores(left, right)
        self.assertEqual(result['right_end_minus_start'], -.3)
        self.assertEqual(result['right_start_minus_pooled'], .4)
        self.assertAlmostEqual(result['interaction'], .4)

    def test_joint_decisions_and_fallback(self):
        positive = dict(mean=.02, low=.01, high=.03)
        negative = dict(mean=-.02, low=-.03, high=-.01)
        unresolved = dict(mean=.01, low=-.01, high=.03)
        values = dict.fromkeys(study.MEASURES, positive)
        for right, interaction, expected in [(positive, positive, 'END_BOTH'),
                                             (negative, positive, 'EDGE_REVERSAL'),
                                             (unresolved, positive, 'CONTEXT_INTERACTION'),
                                             (unresolved, unresolved, 'UNRESOLVED')]:
            view = dict(values, right_end_minus_start=right, interaction=interaction)
            self.assertEqual(study.decide({'ZL': view, 'IT': view}), expected)
