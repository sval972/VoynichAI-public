import unittest
from src.corpus.campaign_slots import project


class SlotsTests(unittest.TestCase):
    def test_clear_groups_and_preferred_moves(self):
        r = project("d")
        self.assertEqual(r["single_count"],3)
        self.assertEqual(r["preferred"][0][10],"d")
        self.assertEqual(project("ckheeeiii")["spelling"],"KBU")
        self.assertIsNone(project("c?h"))
        self.assertIsNone(project("g"))

    def test_categories_and_alternatives(self):
        self.assertEqual(project("qoqo")["classification"],"separable")
        self.assertEqual(project("qoqo")["separable_counts"],{2:4})
        self.assertEqual(project("qqq")["classification"],"unstructured")
