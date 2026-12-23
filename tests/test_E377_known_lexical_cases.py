import unittest
from tools.E377_known_lexical_cases import inventories,select_words,build_case,omission_runs,VIEWS
WORDS=['abcd','abce','abcf','abde','acde','bcde','abcdd','abcdee','abccdd','abcdfg']
def rows():return [dict(view=v,candidates=[dict(word=w,fit_count=1) for w in WORDS]) for v in VIEWS]
class KnownCaseFixtures(unittest.TestCase):
    def test_literal_preservation(self):r=rows();r[0]['candidates'].append(dict(word='מםאב',fit_count=2));self.assertIn(dict(word='מםאב',fit_count=2),inventories(r)[VIEWS[0]])
    def test_duplicate_refusal(self):
        r=rows();r[0]['candidates'].append(r[0]['candidates'][0])
        with self.assertRaises(ValueError):inventories(r)
    def test_missing_view(self):
        with self.assertRaises(ValueError):inventories(rows()[:-1])
    def test_length_and_distinct(self):s=select_words(WORDS+['abc','abcdefg'],2);self.assertEqual(len(set(s)),6);self.assertTrue(all(4<=len(w)<=6 for w in s))
    def test_deterministic_selection(self):self.assertEqual(select_words(WORDS,2),select_words(WORDS,2))
    def test_shared_selection(self):
        s=select_words(WORDS,2);used=set(s[0])
        for i in range(1,6):self.assertEqual(len(set(s[i])-used),min(len(set(w)-used) for w in WORDS if w not in s[:i]));used.update(s[i])
    def test_key_roundtrip(self):c,t=build_case(VIEWS[0],0,inventories(rows())[VIEWS[0]]);key={g:p for p,g in t['full_encoding_key']};self.assertEqual([''.join(key[g] for g in q) for q in c['queries']],t['selected_plain_words'])
    def test_final_forms_distinct(self):r=rows();r[2]['candidates']+= [dict(word='מםאב',fit_count=2)];c,t=build_case(VIEWS[2],0,inventories(r)[VIEWS[2]]);key=dict(t['full_encoding_key']);self.assertNotEqual(key['מ'],key['ם'])
    def test_seven_runs(self):c,t=build_case(VIEWS[0],0,inventories(rows())[VIEWS[0]]);r=omission_runs(c,t);self.assertEqual(len(r),7);self.assertIsNone(r[0]['omitted_word']);self.assertEqual([x['omitted_word'] for x in r[1:]],t['selected_plain_words'])
    def test_insufficient_pool(self):
        with self.assertRaises(ValueError):select_words(['abcd'],2)
