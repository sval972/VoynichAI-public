import unittest,copy
from itertools import permutations
from functools import lru_cache
from src.statistics.relaxed_key_domains import RelaxedKeyDomains,has_matching,complete_edge_filter
from src.statistics.unknown_key_junction import UnknownKeyJunction
from src.statistics.pruned_key_junction import PrunedKeyJunction
from tools.E744_cases import cases

def literal_count(words,rules,target):
    rules=[dict(id='ID',u='',v='',w='')]+rules
    @lru_cache(None)
    def count(position,prefix):
        n=0
        for word in words:
            for rule in rules:
                length=len(word)-len(prefix)-len(rule['u'])
                if length<0:continue
                middle=word[len(prefix):len(prefix)+length]
                if word!=prefix+middle+rule['u']:continue
                emission=middle+rule['w']
                if not target.startswith(emission,position):continue
                end=position+len(emission);pending=rule['v']
                if end==len(target) and not pending:n+=1
                else:
                    assert (end,int(not pending))>(position,int(not prefix));n+=count(end,pending)
        return n
    return count(0,'')

def exact_keys(case):
    cipher=case['ciphertext'];visible=max(cipher)+1 if cipher else 0;found=[]
    for key in permutations(range(len(case['alphabet'])),visible):
        text=''.join(case['alphabet'][key[c]] for c in cipher);count=literal_count(case['words'],case['rules'],text)
        if count:found.append(dict(mapping=list(key),labelled_count=str(count)))
    return found

class TestRelaxedKeyDomains(unittest.TestCase):
    def test_registered_matrix_against_all_keys(self):
        for case in cases():
            with self.subTest(case=case['id']):
                pruner=RelaxedKeyDomains(case['words'],case['rules'],case['alphabet']);result=pruner.propagate(case['ciphertext']);reference=exact_keys(case)
                self.assertNotEqual(result['status'],'CENSORED')
                for key in reference:self.assertTrue(all(v in result['domains'][c] for c,v in enumerate(key['mapping'])))
                old=UnknownKeyJunction(case['words'],case['rules'],case['alphabet']).search(case['ciphertext'])
                new=PrunedKeyJunction(case['words'],case['rules'],case['alphabet']).search(case['ciphertext'],domains=result['domains'],allowed_records=complete_edge_filter(result))
                expected={tuple(r['mapping']):r['labelled_count'] for r in reference}
                for answer in (old,new):self.assertEqual(answer['summary']['status'],'EXACT');self.assertEqual({tuple(r['mapping']):r['derivation_count_in_retained_graph'] for r in answer['accepted_keys']},expected)
    def test_impossible_value_removed(self):
        c=cases()[1];r=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']).propagate(c['ciphertext']);self.assertEqual(r['domains'],[[0,1]])
    def test_fixedpoint_is_not_solution(self):
        c=cases()[-1];r=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']).propagate(c['ciphertext']);self.assertEqual(r['status'],'FIXPOINT');self.assertTrue(all(r['domains']));self.assertEqual(exact_keys(c),[])
    def test_matching_support(self):
        d=[{0,1},{0,1},{0,1,2}];self.assertTrue(has_matching(d));self.assertFalse(has_matching(d,(2,0)));self.assertTrue(has_matching(d,(2,2)))
    def test_hall_pruning(self):
        r=RelaxedKeyDomains(['a','b','c'],[],list('abc')).propagate([0,1,2],domains=[{0,1},{0,1},{0,1,2}]);self.assertEqual(r['domains'],[[0,1],[0,1],[2]])
    def test_no_matching_certificate(self):
        c=cases()[7];r=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']).propagate(c['ciphertext']);self.assertEqual(r['status'],'NO_KEY');self.assertEqual(r['reason'],'NO_INJECTIVE_MATCHING')
    def test_censors_never_use_partial_graph(self):
        c=cases()[1]
        for kwargs in [dict(max_states=0),dict(max_edges=0),dict(max_passes=0),dict(seconds_cap=0)]:
            with self.subTest(kwargs=kwargs):
                r=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']).propagate(c['ciphertext'],**kwargs);self.assertEqual(r['status'],'CENSORED');self.assertEqual(r['domains'],[[0,1,2]]);self.assertIsNone(complete_edge_filter(r))
    def test_singleton_known_map(self):
        r=RelaxedKeyDomains(['a','b'],[],list('ab')).propagate([0,1],domains=[{1},{0}]);self.assertEqual(r['status'],'FIXPOINT');self.assertEqual(r['domains'],[[1],[0]])
    def test_zero_identity_word(self):
        c=cases()[3];r=RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']).propagate(c['ciphertext']);self.assertEqual(len(exact_keys(c)),3);self.assertTrue(any(e['end']==r['last_complete_graph']['states'][i][0] for i,es in enumerate(r['last_complete_graph']['edges']) for e in es))
    def test_empty_cipher_not_empty_word_sequence(self):self.assertEqual(RelaxedKeyDomains(['a'],[],['a']).propagate([])['status'],'NO_KEY')
    def test_input_guards(self):
        p=RelaxedKeyDomains(['a','b'],[],list('ab'))
        for cipher,kwargs in [([True],{}),([1],{}),([0],dict(domains=[{3}])),([0],dict(max_passes=-1)),([0],dict(domains=[{True}]))]:
            with self.subTest(cipher=cipher,kwargs=kwargs),self.assertRaises(ValueError):p.propagate(cipher,**kwargs)
    def test_initial_empty_domain_is_proof(self):self.assertEqual(RelaxedKeyDomains(['a'],[],['a']).propagate([0],domains=[set()])['reason'],'INITIAL_EMPTY_DOMAIN')
    def test_inputs_unchanged(self):
        c=cases()[1];before=copy.deepcopy(c);d=[{0,1,2}];RelaxedKeyDomains(c['words'],c['rules'],c['alphabet']).propagate(c['ciphertext'],domains=d);self.assertEqual(c,before);self.assertEqual(d,[{0,1,2}])
    def test_reject_incomplete_filter(self):
        with self.assertRaises(AssertionError):complete_edge_filter(dict(last_complete_graph=dict(complete=False)))
