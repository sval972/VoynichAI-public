from collections import defaultdict
from fractions import Fraction as F
import itertools
import unittest

from tools import E1216 as study


class CausalShelfEdgeTests(unittest.TestCase):
    origin = ('s', 's')

    def graph(self):
        graph = {}
        for context in itertools.product('abs', repeat=2):
            row = {}
            for glyph, emission in (('a', F(3, 5)), ('b', F(2, 5))):
                stop = F(1, 4) if glyph == context[-1] else F(1, 2)
                for end, factor in ((True, stop), (False, 1 - stop)):
                    row[glyph, end] = emission * factor, (context[-1], glyph)
            graph[context] = row
        return graph

    def exhaustive(self, graph, length):
        positions = [defaultdict(F) for _ in range(length)]
        for word in itertools.product('ab', repeat=length):
            events, state, mass = [], self.origin, F(1)
            for i, glyph in enumerate(word, 1):
                events.append((*state, glyph))
                probability, state = graph[state][glyph, i == length]
                mass *= probability
            for event, row in zip(events, positions):
                row[event] += mass
        return [dict(row) for row in positions]

    def test_both_recursions_match_exact_exhaustive_events_and_length_mass(self):
        graph = self.graph()
        for audit in (False, True):
            lengths, positions = study.length_events(graph, self.origin, (3, 6), audit)
            for length in (3, 6):
                expected = self.exhaustive(graph, length)
                self.assertEqual(positions[length], expected)
                self.assertEqual(lengths[length], sum(expected[0].values()))

    def test_common_weights_remove_marginal_length_probability(self):
        graph = self.graph()
        masses, events = study.length_events(graph, self.origin, study.LENGTHS, False)
        weights = {6: F(1, 2), 7: F(1, 4), 8: F(1, 4)}
        changed = {length: mass * length for length, mass in masses.items()}
        changed_events = {length: [{cell: count * length for cell, count in row.items()} for row in rows]
                          for length, rows in events.items()}
        original = study.score(masses, events, weights)
        self.assertEqual(study.score(changed, changed_events, weights), original)
        self.assertEqual(original['differing_mass'], 2.5)
        gains = original['gains']
        self.assertAlmostEqual(gains['end_minus_start'], gains['end_minus_pooled'] - gains['start_minus_pooled'])

    def test_deterministic_lexeme_has_no_clock_signature(self):
        graph = {self.origin: {('a', False): (F(1), ('s', 'a'))},
                 ('s', 'a'): {('a', False): (F(1), ('a', 'a'))},
                 ('a', 'a'): {('a', True): (F(1, 2), ('a', 'a')), ('a', False): (F(1, 2), ('a', 'a'))}}
        masses, events = study.length_events(graph, self.origin, study.LENGTHS, True)
        result = study.score(masses, events, {length: F(1, 3) for length in study.LENGTHS})
        self.assertTrue(all(value == 0 for value in result['gains'].values()))
        self.assertFalse(result['directional'])
