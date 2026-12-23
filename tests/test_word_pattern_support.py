import unittest,itertools
from src.statistics.word_pattern_support import PatternCache,compile_tables

class WordPatternSupportTests(unittest.TestCase):
    def spec(self,**kw):return dict(dict(unit_inventory=[0,1,2],atom_alphabet=list('ab'),max_codeword_length=2,plaintext_words=[[0,1],[1,0],[2,2]],observed_option_groups=[['ab','aa'],['ba']]),**kw)
    def test_literal_rows(self):
        r=compile_tables(self.spec());self.assertEqual(r['status'],'COMPLETE');self.assertIn([[0,'a'],[1,'b']],[x['bindings'] for x in r['tables'][0]['rows']])
    def test_repeat(self):
        r=compile_tables(self.spec(plaintext_words=[[2,2]],observed_option_groups=[['aa']]))
        self.assertEqual(r['tables'][0]['rows'],[dict(bindings=[[2,'a']],supports=[[0,0]])])
    def test_pattern_bijection(self):
        c=PatternCache();a=c.align([7,8,7],'xyx',2);b=c.align([30,31,30],'aba',2)
        self.assertTrue(a['complete'] and b['complete']);self.assertEqual(len(c.entries),1);self.assertEqual(c.hits,1);self.assertEqual(b['rows'],[((30,'a'),(31,'b'))])
    def test_capacity(self):self.assertTrue(compile_tables(self.spec(atom_alphabet=['a'],observed_option_groups=[['aa']]))['original_capacity_impossible'])
    def test_original_unused_capacity(self):
        a=[chr(0xe000+i) for i in range(242)];r=compile_tables(self.spec(unit_inventory=list(range(37)),atom_alphabet=a,plaintext_words=[[0]],observed_option_groups=[[a[0]]]))
        self.assertEqual(r['original_domain'],58806);self.assertEqual(r['tables'][0]['rows'][0]['bindings'],[[0,a[0]]])
    def test_censor(self):self.assertEqual(compile_tables(self.spec(),PatternCache(max_nodes=1))['status'],'CENSORED')
    def test_row_cap(self):self.assertEqual(compile_tables(self.spec(),max_rows_per_group=1)['status'],'CENSORED')
    def test_pair_cap(self):self.assertEqual(compile_tables(self.spec(),max_pairs=1)['status'],'CENSORED')
    def test_cache_cap(self):self.assertEqual(compile_tables(self.spec(),PatternCache(max_entries=1))['status'],'CENSORED')
    def test_duplicates_preserve_support(self):
        r=compile_tables(self.spec(plaintext_words=[[0],[0]],observed_option_groups=[['a','a']]))
        self.assertEqual(r['tables'][0]['rows'][0]['supports'],[[0,0],[0,1],[1,0],[1,1]])
    def test_empty_group(self):self.assertEqual(compile_tables(self.spec(observed_option_groups=[[]]))['tables'][0]['rows'],[])
    def test_refuse(self):
        for s in [self.spec(max_codeword_length=3),self.spec(plaintext_words=[[True]]),dict(self.spec(),hidden=1)]:
            with self.assertRaises(ValueError):compile_tables(s)
    def test_full_key_oracle(self):
        pool=['a','b','aa','ab','ba','bb'];count=0
        for L,words,groups in itertools.product([1,2],[[[0]],[[0,1],[1,0]],[[0,0],[1,1]],[[0,1,2],[2]]],[[['a']],[['aa','ab'],['ba']],[['ab','ba']]]):
            s=self.spec(max_codeword_length=L,plaintext_words=words,observed_option_groups=groups);r=compile_tables(s);self.assertEqual(r['status'],'COMPLETE')
            if r['original_capacity_impossible']:continue
            for v in itertools.permutations(pool[:2] if L==1 else pool,3):
                k=dict(enumerate(v));expected=all(any(''.join(k[u] for u in w) in g for w in words) for g in groups)
                actual=all(any(all(k[u]==v for u,v in row['bindings']) for row in t['rows']) for t in r['tables']);self.assertEqual(actual,expected);count+=1
        self.assertEqual(count,1440)

if __name__=='__main__':unittest.main()
