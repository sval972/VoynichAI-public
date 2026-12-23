from itertools import permutations
from random import Random
import unittest

from tools import E1355 as study


class FirstOrderConcentrationTests(unittest.TestCase):
    def test_adapter_has_exact_distinct_string_class(self):
        line = "ab ab bba"
        expected = study.transitions(line,False)
        members = set()
        for middle in set(permutations(line[1:-1])):
            x = line[0]+"".join(middle)+line[-1]
            if x[:2]==line[:2] and x[-2:]==line[-2:] and study.transitions(x,True)==expected:
                members.add(x)
        encoded = study.encode(line)
        a,b = study.LocalTypeclass(encoded),study.TypeOracle(encoded)
        self.assertEqual(a.size,b.size)
        self.assertEqual(a.size,len(members))
        self.assertGreater(len(members),1)
        r,s = Random(5),Random(5)
        drawn = set()
        for _ in range(256):
            x = study.decode(line,a.sample(r)["line"],False)
            y = study.decode(line,b.sample(s)["line"],True)
            self.assertEqual(x,y)
            self.assertIn(x,members)
            drawn.add(x)
        self.assertEqual(drawn,members)

    def test_singleton_edges_and_space_counts_are_preserved(self):
        line = "a ab bca b"
        expected = study.transitions(line,True)
        sample = study.LocalTypeclass(study.encode(line))
        rng = Random(17)
        for _ in range(30):
            got = study.decode(line,sample.sample(rng)["line"],True)
            self.assertEqual(len(study.verify(line,got,expected,True)),3)
        with self.assertRaises(AssertionError):
            study.encode("a _ b")
        with self.assertRaises(AssertionError):
            study.encode("a b "+("a"*2050))

    def test_previous_order_two_result_is_required_for_contrast(self):
        old = "CONCENTRATION_WITHIN_CONDITIONAL_REFERENCE"
        self.assertEqual(study.classify(old,old),"CONCENTRATION_RETAINED_AT_ORDER_ONE")
        self.assertEqual(study.classify(old,"CONDITIONAL_CONCENTRATION_UNDERPRODUCED"),
                         "ORDER_ONE_MISSES_WHERE_ORDER_TWO_RETAINS")
        with self.assertRaises(AssertionError):
            study.classify("UNRESOLVED",old)
