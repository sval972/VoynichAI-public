import unittest
from tools.E411_reading_equivalence import group_readings
class Readings(unittest.TestCase):
    def test_same_reading_different_keys(self):
        r=group_readings([dict(plaintext_words=['AB']),dict(plaintext_words=['AB'])],'COMPLETE',['AB']);self.assertTrue(r['unique_reading_certified']);self.assertFalse(r['unique_key_certified']);self.assertEqual(r['groups'][0]['solution_indices'],[0,1])
    def test_false_unique(self):self.assertEqual(group_readings([dict(plaintext_words=['AB'])],'COMPLETE',['BA'])['classification'],'FALSE_UNIQUE_READING')
    def test_censored_refusal(self):
        r=group_readings([dict(plaintext_words=['AB'])],'CENSORED',['AB']);self.assertFalse(r['unique_reading_certified']);self.assertEqual(r['classification'],'CENSORED')
    def test_no_match(self):self.assertEqual(group_readings([],'COMPLETE',['AB'])['classification'],'NO_MATCH')
    def test_unicode_not_normalized(self):
        r=group_readings([dict(plaintext_words=['\u00e9']),dict(plaintext_words=['e\u0301'])],'COMPLETE',['\u00e9']);self.assertEqual(r['reading_groups_found'],2)
    def test_full_query_order(self):
        r=group_readings([dict(plaintext_words=['AB','BA']),dict(plaintext_words=['BA','AB'])],'COMPLETE',['AB','BA']);self.assertEqual(r['reading_groups_found'],2)
    def test_malformed(self):
        with self.assertRaises(ValueError):group_readings([dict(plaintext_words=[])],'COMPLETE',['A'])
