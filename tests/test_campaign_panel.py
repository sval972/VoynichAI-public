import random
import unittest
from src.statistics.campaign_generators import Naibbe, normalized_words, script_line
from src.statistics.campaign_panel import summarize


class PanelTests(unittest.TestCase):
    def test_edges_use_equal_lines_and_recurrence_resets_by_page(self):
        result = summarize([("p",["aaa","b","b"]),("q",["b","ccc","ccc","a"])])
        s = result["statistics"]
        self.assertEqual(s[26],0)
        self.assertEqual(s[27],-1)
        self.assertEqual(s[7],2/9)
        self.assertEqual(result["support"]["prior_identical"],2)
        self.assertEqual(s[9],{1:1})
        self.assertEqual(s[15],0)

    def test_lack_of_events_remains_missing(self):
        s=summarize([("p",["a"])])["statistics"]
        for k in (2,7,8,9,15,26,27):
            self.assertIsNone(s[k])

    def test_tandem_expectation_counts_every_adjacent_position(self):
        s=summarize([("p",["aba"])])["statistics"]
        self.assertAlmostEqual(s[15],-1/3)

    def test_adapters(self):
        self.assertEqual(normalized_words("Kyrie, Wá!"),["cyrie","uua"])
        self.assertEqual(script_line("pater", "abbreviate",random.Random(1))[0][-1],"v")
        self.assertEqual(script_line("er", "abbreviate",random.Random(1)),
                         script_line("er", "plain",random.Random(1)))
        for word in ("pater","futur","scrutatur"):
            self.assertEqual(len(script_line(word,"abbreviate",random.Random(7))[0]),
                             len(script_line(word,"delete",random.Random(7))[0]))
        a, b = Naibbe(87), Naibbe(87)
        self.assertEqual(a.line("Arma virumque cano"),b.line("Arma virumque cano"))
        with self.assertRaises(ValueError):
            a.line("α")
