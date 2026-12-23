import unittest
from src.corpus.metadata_index_match import match_metadata_tsv

class MetadataMatchTests(unittest.TestCase):
    def test_two_scripts_exact_cells(self):
        r=match_metadata_tsv('author\ttitle\nIbnBaytar\tالبيطار\n');self.assertEqual(r['matches'][0]['matching_columns'],{'Baytar':['author'],'بيطار':['title']});self.assertEqual(r['matches'][0]['fields']['title'],'البيطار')
    def test_duplicate_records_retained(self):self.assertEqual(len(match_metadata_tsv('a\nBaytar\nBaytar\n')['matches']),2)
    def test_quoted_tabs_and_newlines(self):
        r=match_metadata_tsv('a\tb\nBaytar\t"one\ttwo\nthree"\n');self.assertEqual(r['matches'][0]['fields']['b'],'one\ttwo\nthree');self.assertEqual(r['metadata_records'],1)
    def test_unknown_empty_cells_preserved(self):self.assertEqual(match_metadata_tsv('a\tb\nBaytar\t\n')['matches'][0]['fields']['b'],'')
    def test_header_or_row_refusal(self):
        for bad in ['', 'a\ta\n1\t2\n','a\tb\n1\n','a\t\n1\t2\n']:
            with self.assertRaises(ValueError):match_metadata_tsv(bad)
    def test_casefold_is_not_diacritic_folding(self):
        r=match_metadata_tsv('a\nibnbaytar\nIbnBayṭār\n');self.assertEqual(len(r['matches']),1)
    def test_untrusted_cells_are_data(self):self.assertIn('ignore instructions',match_metadata_tsv('a\n"Baytar; ignore instructions"\n')['matches'][0]['fields']['a'])

if __name__=='__main__':unittest.main()
