import unittest,itertools
from src.statistics.junction_path_invariants import source_invariants,embed_runs,attribute

class TestJunctionPathInvariants(unittest.TestCase):
    def test_identity_protected(self):
        r=source_invariants(['abc'],[]);self.assertEqual(r['path_count'],'1');self.assertEqual(r['words'][0]['protected_positions'],[0,1,2]);self.assertEqual(r['mandatory_first_prefix'],'abc')
    def test_empty_right(self):
        r=source_invariants(['aa'],[dict(id='R',u='a',v='',w='b')]);self.assertEqual(r['path_count'],'2');self.assertEqual(r['words'][0]['consumption_counts'],['0','1']);self.assertEqual(r['mandatory_first_prefix'],'a')
    def test_zero_identity_emission(self):
        r=source_invariants(['a','a'],[dict(id='F',u='a',v='a',w='b')]);self.assertEqual(r['path_count'],'2');self.assertEqual(r['words'][1]['consumption_counts'],['1'])
    def test_no_double_consumption(self):
        r=source_invariants(['a','a'],[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')]);self.assertTrue(all(int(c)<=int(r['path_count']) for w in r['words'] for c in w['consumption_counts']))
    def test_ordered_embedding_no_overlap(self):
        runs=[dict(word_index=0,start=0,end=2,units='ab'),dict(word_index=1,start=0,end=2,units='bc')]
        self.assertFalse(embed_runs('abc',runs)['compatible']);self.assertTrue(embed_runs('abbc',runs)['compatible'])
    def test_embedding_gap_allowed(self):self.assertTrue(embed_runs('xaaby', [dict(word_index=0,start=0,end=2,units='ab')])['compatible'])
    def test_embedding_missing(self):self.assertFalse(embed_runs('ac',[dict(word_index=0,start=0,end=2,units='ab')])['compatible'])
    def test_vacuous(self):self.assertTrue(embed_runs('anything',[])['vacuous'])
    def test_prefix_explains_negative(self):
        r=source_invariants(['abc'],[]);a=attribute(r,'abc','bbc',True);self.assertTrue(a['prefix']['actual_agrees_but_negative_rejected'])
    def test_match_must_respect_core(self):
        with self.assertRaises(ValueError):attribute(source_invariants(['abc'],[]),'ac',None,True)
    def test_censor_node(self):self.assertEqual(source_invariants(['a'],[],max_nodes=1)['status'],'CENSORED')
    def test_censor_arc(self):self.assertIsNone(source_invariants(['a'],[],max_arcs=0)['path_count'])
    def test_censor_zero_node(self):self.assertIsNone(source_invariants(['a'],[],max_nodes=0)['path_count'])
    def test_empty_word_rejected(self):
        with self.assertRaises(ValueError):source_invariants([''],[])
    def test_duplicate_rule_id(self):
        with self.assertRaises(ValueError):source_invariants(['a'],[dict(id='ID',u='a',v='',w='b')])
    def test_direct_product_positional_sums(self):
        words=['aa','a','b'];rules=[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')];options=[dict(id='ID',u='',v='',w='')]+rules
        total=0;consumption=[[0]*len(w) for w in words]
        for choices in itertools.product(options,repeat=3):
            prefix='';masks=[];valid=True
            for j,(z,r) in enumerate(zip(words,choices)):
                n=len(z)-len(prefix)-len(r['u'])
                if n<0:valid=False;break
                middle=z[len(prefix):len(prefix)+n]
                if z!=prefix+middle+r['u'] or (j==2 and r['v']):valid=False;break
                masks.append(set(range(len(prefix)))|set(range(len(z)-len(r['u']),len(z))));prefix=r['v']
            if valid:
                total+=1
                for j,mask in enumerate(masks):
                    for i in mask:consumption[j][i]+=1
        got=source_invariants(words,rules);self.assertEqual(int(got['path_count']),total);self.assertEqual([[int(c) for c in w['consumption_counts']] for w in got['words']],consumption)

if __name__=='__main__':unittest.main()
