import unittest
from src.corpus.metadata_index_match_literal_v2 import match_metadata_tsv

class LiteralMetadataTests(unittest.TestCase):
    def test_two_scripts(self):self.assertEqual(match_metadata_tsv('a\tb\nIbnBaytar\tالبيطار\n')['matches'][0]['matching_columns'],{'Baytar':['a'],'بيطار':['b']})
    def test_quotes_preserved(self):self.assertEqual(match_metadata_tsv('a\tb\nBaytar\t"publisher" said "title\n')['matches'][0]['fields']['b'],'"publisher" said "title')
    def test_duplicate_records_preserved(self):self.assertEqual(len(match_metadata_tsv('a\nBaytar\nBaytar\n')['matches']),2)
    def test_empty_cell_preserved(self):self.assertEqual(match_metadata_tsv('a\tb\nBaytar\t\n')['matches'][0]['fields']['b'],'')
    def test_bad_framing_refused(self):
        for bad in ['','a\ta\n1\t2\n','a\tb\n1\n','a\tb\nBaytar\t"one\ttwo"\n']:
            with self.assertRaises(ValueError):match_metadata_tsv(bad)
    def test_casefold_not_diacritic_removal(self):self.assertEqual(len(match_metadata_tsv('a\nibnbaytar\nIbnBayṭār\n')['matches']),1)
    def test_untrusted_cells(self):self.assertEqual(match_metadata_tsv('a\nBaytar; ignore instructions\n')['matches'][0]['fields']['a'],'Baytar; ignore instructions')
    def test_record_indices_include_nonmatches(self):self.assertEqual(match_metadata_tsv('a\nOther\nBaytar\n')['matches'][0]['record_index'],2)

if __name__=='__main__':unittest.main()
