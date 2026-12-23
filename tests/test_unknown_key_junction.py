import unittest,itertools
from collections import Counter
from src.statistics.unknown_key_junction import UnknownKeyJunction,equality_signature,extend_injection
from src.statistics.inverse_word_junction import CompilerCensored

class TestUnknownKeyJunction(unittest.TestCase):
    def model(self,words=('a','aa','b'),rules=(),alphabet='abc',**kw):return UnknownKeyJunction(words,rules,alphabet,**kw)
    def test_signature_renaming(self):self.assertEqual(equality_signature('abaca'),equality_signature([8,1,8,4,8]))
    def test_signature_repeat_distinguished(self):self.assertNotEqual(equality_signature('aba'),equality_signature('abb'))
    def test_extend_repeated(self):self.assertEqual(extend_injection((-1,-1),[0,1,0],'aba',{'a':0,'b':1}),(0,1))
    def test_extend_noninjective_rejected(self):self.assertIsNone(extend_injection((-1,-1),[0,1],'aa',{'a':0}))
    def test_extend_global_conflict(self):self.assertIsNone(extend_injection((0,-1),[1],'a',{'a':0}))
    def test_known_map_count(self):
        r=self.model().search([0,0],initial_map=[0]);self.assertEqual(r['summary']['exact_key_count'],1);self.assertEqual(r['summary']['exact_analysis_count'],'2')
    def test_keycount_vs_derivations(self):
        r=self.model().search([0,0]);self.assertEqual(r['summary']['exact_key_count'],2);self.assertEqual(r['summary']['exact_analysis_count'],'3')
    def test_empty_cipher_not_empty_sequence(self):self.assertEqual(self.model().search([])['summary']['exact_key_count'],0)
    def test_unknown_keys_are_fully_assigned(self):self.assertTrue(all(-1 not in k['mapping'] for k in self.model().search([0,1])['accepted_keys']))
    def test_initial_noninjective_rejected(self):
        with self.assertRaises(ValueError):self.model().search([0,1],initial_map=[0,0])
    def test_invalid_cipher_domain(self):
        with self.assertRaises(ValueError):self.model().search([1])
    def test_bool_cipher_rejected(self):
        with self.assertRaises(ValueError):self.model().search([True])
    def test_unknown_initial_unit_rejected(self):
        with self.assertRaises(ValueError):self.model().search([0],initial_map=[3])
    def test_wrong_initial_size(self):
        with self.assertRaises(ValueError):self.model().search([0],initial_map=[])
    def test_node_censor_count_null(self):
        s=self.model(['a','b']).search([0,0],max_states=1)['summary'];self.assertEqual(s['status'],'CENSORED');self.assertIsNone(s['exact_key_count']);self.assertEqual(s['valid_key_count_lower_bound'],0)
    def test_edge_censor_count_null(self):self.assertIsNone(self.model().search([0],max_edges=0)['summary']['exact_analysis_count'])
    def test_zero_state_censor(self):self.assertEqual(self.model().search([0],max_states=0)['summary']['status'],'CENSORED')
    def test_time_censor(self):self.assertEqual(self.model().search([0],seconds_cap=0)['summary']['reason'],'TIME_CAP')
    def test_source_empty_right_and_zero_identity(self):
        rules=[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')];r=self.model(['a'],rules).search([0],initial_map=[1]);self.assertEqual(r['summary']['exact_analysis_count'],'1');self.assertEqual(r['accepted_keys'][0]['witness']['emissions'],['b',''])
    def test_internal_empty_right(self):
        r=self.model(['a','b'],[dict(id='T',u='a',v='',w='c')]).search([0,1],initial_map=[2,1]);self.assertGreater(int(r['summary']['exact_analysis_count']),0)
    def test_word_reuse(self):self.assertEqual(self.model(['a']).search([0,0,0],initial_map=[0])['accepted_keys'][0]['witness']['words'],['a']*3)
    def test_compiler_censor(self):
        with self.assertRaises(CompilerCensored):self.model(max_records=0)
    def test_source_word_input_order_irrelevant(self):
        a=self.model(['a','aa','b']).search([0,0]);b=self.model(['b','aa','a']).search([0,0]);self.assertEqual(a['accepted_keys'],b['accepted_keys'])
    def test_retained_partial_lower_bounds_have_witness(self):
        r=self.model(['a','b']).search([0],max_edges=1);self.assertEqual(r['summary']['status'],'CENSORED');self.assertEqual(r['summary']['valid_key_count_lower_bound'],1);self.assertEqual(len(r['accepted_keys']),1);self.assertFalse(r['accepted_keys'][0]['exact_count'])
    def test_tiny_all_injective_maps_and_direct_products(self):
        words=['a','b'];rules=[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')];allrules=[dict(id='ID',u='',v='',w='')]+rules;m=self.model(words,rules)
        # Enumerate finite word/rule products for all targetstrings up to2units.
        targets={''.join(s) for n in (1,2) for s in itertools.product('abc',repeat=n)};counts=Counter()
        for n in range(1,7):
            for sequence in itertools.product(words,repeat=n):
                for choices in itertools.product(allrules,repeat=n):
                    prefix='';output='';valid=True
                    for j,(word,r) in enumerate(zip(sequence,choices)):
                        gap=len(word)-len(prefix)-len(r['u'])
                        if gap<0:valid=False;break
                        middle=word[len(prefix):len(prefix)+gap]
                        if word!=prefix+middle+r['u'] or (j==n-1 and r['v']):valid=False;break
                        output+=middle+r['w'];prefix=r['v']
                    if valid and output in targets:counts[output]+=1
        for cipher in [(0,),(0,0),(0,1)]:
            visible=max(cipher)+1;expected={}
            for key in itertools.permutations(range(3),visible):
                surface=''.join('abc'[key[c]] for c in cipher)
                if counts[surface]:expected[key]=counts[surface]
            got=m.search(cipher);actual={tuple(k['mapping']):int(k['derivation_count_in_retained_graph']) for k in got['accepted_keys']}
            self.assertEqual(got['summary']['status'],'EXACT');self.assertEqual(actual,expected)

if __name__=='__main__':unittest.main()
