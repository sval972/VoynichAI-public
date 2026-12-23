import unittest,itertools
from collections import Counter
from src.statistics.fixed_word_junction import FixedWordJunction,rotate_first_sound

class TestFixedWordJunction(unittest.TestCase):
    def system(self,rr=()):return FixedWordJunction(rr,'abcHs')
    def test_identity(self):self.assertEqual(self.system().solve(['a','b'],'ab')['count'],'1')
    def test_no_match(self):self.assertEqual(self.system().solve(['a','b'],'aa')['count'],'0')
    def test_empty_right_internal(self):self.assertEqual(self.system([dict(id='S',u='s',v='',w='H')]).solve(['s','a'],'Ha')['count'],'1')
    def test_empty_right_final(self):self.assertEqual(self.system([dict(id='S',u='s',v='',w='H')]).solve(['s'],'H')['count'],'1')
    def test_final_nonempty_prefix_disallowed(self):self.assertEqual(self.system([dict(id='F',u='a',v='b',w='c')]).solve(['a'],'c')['count'],'0')
    def test_zero_identity_emission(self):
        r=self.system([dict(id='F',u='a',v='a',w='b')]).solve(['a','a'],'b');self.assertEqual(r['count'],'1');self.assertEqual(r['witness']['emissions'],['b',''])
    def test_no_double_consumption(self):self.assertEqual(self.system([dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')]).solve(['a','a'],'bc')['count'],'0')
    def test_labelled_ambiguity(self):
        r=self.system([dict(id='A',u='a',v='b',w='ab')]).solve(['a','b'],'ab');self.assertEqual(r['count'],'2');self.assertEqual(r['witness']['returned_witnesses'],1)
    def test_duplicate_pattern_ids_retained(self):self.assertEqual(self.system([dict(id='A',u='a',v='',w='b'),dict(id='B',u='a',v='',w='b')]).solve(['a'],'b')['count'],'2')
    def test_duplicate_id_rejected(self):
        with self.assertRaises(ValueError):self.system([dict(id='ID',u='a',v='',w='b')])
    def test_cancel_rejected(self):
        with self.assertRaises(ValueError):self.system([dict(id='X',u='a',v='a',w='')])
    def test_empty_left_rejected(self):
        with self.assertRaises(ValueError):self.system([dict(id='X',u='',v='a',w='b')])
    def test_unknown_rule(self):
        with self.assertRaises(ValueError):self.system([dict(id='X',u='a',v='',w='z')])
    def test_unknown_word(self):
        with self.assertRaises(ValueError):self.system().solve(['z'],'a')
    def test_unknown_target(self):
        with self.assertRaises(ValueError):self.system().solve(['a'],'z')
    def test_empty_word(self):
        with self.assertRaises(ValueError):self.system().solve([''],'')
    def test_empty_sequence(self):
        with self.assertRaises(ValueError):self.system().solve([],'')
    def test_empty_target_zero(self):self.assertEqual(self.system().solve(['a'],'')['count'],'0')
    def test_state_censor(self):self.assertIsNone(self.system().solve(['a'],'a',max_states=1)['count'])
    def test_zero_state_censor(self):self.assertEqual(self.system().solve(['a'],'a',max_states=0)['status'],'CENSORED')
    def test_edge_censor(self):self.assertIsNone(self.system().solve(['a'],'a',max_edges=0)['count'])
    def test_negative_cap(self):
        with self.assertRaises(ValueError):self.system().solve(['a'],'a',max_states=-1)
    def test_rotation(self):self.assertEqual(rotate_first_sound("'~a",list('abc'))['target'],"'~b")
    def test_rotation_wrap(self):self.assertEqual(rotate_first_sound('c',list('abc'))['target'],'a')
    def test_no_sound_rotation(self):self.assertEqual(rotate_first_sound("'~",list('abc'))['status'],'NOT_DEFINED')
    def test_direct_finite_product(self):
        rr=[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')];system=self.system(rr);words=['a','a','b'];allrules=[dict(id='ID',u='',v='',w='')]+rr;counts=Counter()
        for sequence in itertools.product(allrules,repeat=3):
            incoming='';output='';valid=True
            for j,(word,r) in enumerate(zip(words,sequence)):
                middle_length=len(word)-len(incoming)-len(r['u'])
                if middle_length<0:valid=False;break
                middle=word[len(incoming):len(incoming)+middle_length]
                if word!=incoming+middle+r['u'] or (j==2 and r['v']):valid=False;break
                output+=middle+r['w'];incoming=r['v']
            if valid:counts[output]+=1
        self.assertEqual(int(system.solve(words)['count']),sum(counts.values()))
        for surface in list(counts)+['','aaaaaa']:
            r=system.solve(words,surface);self.assertEqual(int(r['count']),counts[surface])
            if r['witness']:self.assertEqual(''.join(r['witness']['emissions']),surface)

if __name__=='__main__':unittest.main()
