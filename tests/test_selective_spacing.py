import unittest

from tools import E1239 as study


def make_prediction(cuts, log_top, exact=False):
    return dict(cuts=cuts, tied=cuts is None, count=None if cuts is None else len(cuts)+1,
                log_top=log_top, exact=exact)


class SelectiveSpacingTests(unittest.TestCase):
    def test_selection_uses_only_predictions_and_preserves_exact_coverage(self):
        rows = [
            dict(source_index=8, predictions=dict(forward=make_prediction([1, 2], -3), reverse=make_prediction([1, 2], -2))),
            dict(source_index=4, predictions=dict(forward=make_prediction([2, 3], -1), reverse=make_prediction([1, 3], -4))),
            dict(source_index=3, predictions=dict(forward=make_prediction([1, 2], -1), reverse=make_prediction(None, -.2))),
            dict(source_index=1, predictions=dict(forward=make_prediction(None, -.1), reverse=make_prediction([1, 2], -.3))),
        ]
        expected = dict(agreement={8}, forward={3}, reverse={1})
        for audit in (False, True):
            self.assertEqual(study.choices(rows, audit), expected)

    def test_truth_is_scored_after_selection_and_empty_groups_retained(self):
        rows = [
            dict(source_index=1, group='f1', glyphs=5, true=[1, 2],
                 predictions=dict(forward=make_prediction([1, 2], -2, True),
                                  reverse=make_prediction([1, 2], -3, True))),
            dict(source_index=2, group='f1', glyphs=5, true=[1, 2],
                 predictions=dict(forward=make_prediction([2, 3], -1),
                                  reverse=make_prediction([1, 2], -.5, True))),
        ]
        for audit in (False, True):
            _, group = study.score_group(rows, audit)
            self.assertEqual(group['wins'], dict(agreement=1, forward=0, reverse=1))
            _, empty = study.score_group(rows[1:], audit)
            self.assertEqual(empty['accepted'], 0)
            self.assertEqual(empty['lines'], 1)
