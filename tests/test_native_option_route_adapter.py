import unittest
from src.statistics.native_option_route_adapter import append_route_groups
class NativeOptionAdapterTests(unittest.TestCase):
    def test_forward_options_remain_one_group(self):self.assertEqual(append_route_groups(['01'],[[['Aa','Bb'],['Bb','Aa']]],{'Aa':'0','Bb':'1'},'FORWARD'),[['01'],['01','10']])
    def test_only_added_units_reversed(self):self.assertEqual(append_route_groups(['01'],[[['Aa','Bb']]],{'Aa':'0','Bb':'1'},'REVERSED_UNITS'),[['01'],['10']])
    def test_multiletter_label_not_reversed(self):self.assertEqual(append_route_groups(['0'],[[['AB','CD']]],{'AB':'0','CD':'1'},'REVERSED_UNITS'),[['0'],['10']])
    def test_duplicate_routes_refused(self):
        with self.assertRaises(ValueError):append_route_groups(['0'],[[['A'],['A']]],{'A':'0'},'FORWARD')
    def test_alias_atom_map_refused(self):
        with self.assertRaises(ValueError):append_route_groups(['0'],[[['A']]],{'A':'0','B':'0'},'FORWARD')
    def test_unknown_unit_or_direction_refused(self):
        for paths,direction in [([[['B']]],'FORWARD'),([[['A']]],'BACK')]:
            with self.assertRaises(ValueError):append_route_groups(['0'],paths,{'A':'0'},direction)
    def test_inputs_preserved(self):
        original=['01'];paths=[[['A','B']]];append_route_groups(original,paths,{'A':'0','B':'1'},'REVERSED_UNITS');self.assertEqual(original,['01']);self.assertEqual(paths,[[['A','B']]])
if __name__=='__main__':unittest.main()
