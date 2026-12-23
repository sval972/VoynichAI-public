import unittest,itertools
from collections import Counter
from src.statistics.inverse_word_junction import InverseLexicon,CompilerCensored

class TestInverseWordJunction(unittest.TestCase):
    def model(self,words=('a','aa','b'),rules=(),**kw):return InverseLexicon(words,rules,'abcHs',**kw)
    def test_identity_ambiguity(self):self.assertEqual(self.model().query('aaa').summary['count'],'3')
    def test_no_solution(self):self.assertEqual(self.model(words=['aa']).query('a').summary['count'],'0')
    def test_empty_surface_not_empty_sequence(self):self.assertEqual(self.model().query('').summary['count'],'0')
    def test_word_reuse(self):self.assertEqual(self.model(words=['a']).query('aaa').summary['witness']['words'],['a']*3)
    def test_source_empty_right_internal(self):
        m=self.model(['s','a'],[dict(id='S',u='s',v='',w='H')]);self.assertEqual(m.query('Ha').summary['count'],'1')
    def test_source_empty_right_final(self):self.assertEqual(self.model(['s'],[dict(id='S',u='s',v='',w='H')]).query('H').summary['count'],'1')
    def test_zero_identity(self):
        r=self.model(['a'],[dict(id='F',u='a',v='a',w='b')]).query('b');self.assertEqual(r.summary['count'],'1');self.assertEqual(r.summary['witness']['emissions'],['b',''])
    def test_duplicate_labels_counted(self):self.assertEqual(self.model(['a'],[dict(id='A',u='a',v='',w='b'),dict(id='B',u='a',v='',w='b')]).query('b').summary['count'],'2')
    def test_disjointness(self):
        r=self.model(['a'],[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')]).query('bc');self.assertEqual(r.summary['count'],'1');self.assertEqual(r.summary['witness']['words'],['a']*3)
    def test_empty_lexical_word(self):
        with self.assertRaises(ValueError):self.model([''])
    def test_empty_lexicon(self):
        with self.assertRaises(ValueError):self.model([])
    def test_duplicate_words(self):
        with self.assertRaises(ValueError):self.model(['a','a'])
    def test_unknown_word_unit(self):
        with self.assertRaises(ValueError):self.model(['z'])
    def test_unknown_target_unit(self):
        with self.assertRaises(ValueError):self.model().query('z')
    def test_duplicate_rule_id(self):
        with self.assertRaises(ValueError):self.model(['a'],[dict(id='ID',u='a',v='',w='b')])
    def test_cancelling_rule_rejected(self):
        with self.assertRaises(ValueError):self.model(['a'],[dict(id='X',u='a',v='a',w='')])
    def test_empty_left_rejected(self):
        with self.assertRaises(ValueError):self.model(['a'],[dict(id='X',u='',v='a',w='b')])
    def test_compiler_record_censor(self):
        with self.assertRaises(CompilerCensored) as cm:self.model(['a'],max_records=0)
        self.assertIsNone(cm.exception.certificate['count'])
    def test_compiler_node_censor(self):
        with self.assertRaises(CompilerCensored):self.model(['a'],max_nodes=0)
    def test_query_state_censor(self):self.assertIsNone(self.model().query('aa',max_states=1).summary['count'])
    def test_query_edge_censor(self):self.assertEqual(self.model().query('a',max_edges=0).summary['status'],'CENSORED')
    def test_query_zero_state(self):self.assertIsNone(self.model().query('a',max_states=0).summary['count'])
    def test_provider_alternative(self):
        m=self.model();r=m.query('aa');d=m.provider_diagnostic(r,['aa']);self.assertEqual(d['provider_count'],'1');self.assertEqual(d['alternative_count'],'1');self.assertNotEqual(d['alternative_witness']['words'],['aa'])
    def test_provider_unique_sequence_with_rule_ambiguity(self):
        m=self.model(['a'],[dict(id='A',u='a',v='',w='a')]);d=m.provider_diagnostic(m.query('a'),['a']);self.assertEqual(d['provider_count'],'2');self.assertEqual(d['alternative_count'],'0')
    def test_provider_missing(self):
        m=self.model(['a']);d=m.provider_diagnostic(m.query('a'),['b']);self.assertEqual(d['provider_count'],'0');self.assertEqual(d['alternative_witness']['words'],['a'])
    def test_provider_state_censor_main_unchanged(self):
        m=self.model();r=m.query('aa');d=m.provider_diagnostic(r,['aa'],max_states=0);self.assertEqual(d['status'],'CENSORED_PROVIDER_DIAGNOSTIC');self.assertEqual(r.summary['count'],'2')
    def test_provider_edge_censor(self):
        m=self.model();self.assertIsNone(m.provider_diagnostic(m.query('aa'),['aa'],max_edges=0)['provider_count'])
    def test_main_witness_not_changed_by_provider(self):
        m=self.model();r=m.query('aa');before=dict(r.summary['witness']);m.provider_diagnostic(r,['aa']);self.assertEqual(r.summary['witness'],before)
    def test_monotone_vocabularies(self):self.assertLessEqual(int(self.model(['a']).query('aaa').summary['count']),int(self.model().query('aaa').summary['count']))
    def test_large_exact_count(self):self.assertEqual(self.model(['a','aa']).query('a'*100).summary['count'],'573147844013817084101')
    def test_unknown_rule_unit(self):
        with self.assertRaises(ValueError):self.model(['a'],[dict(id='Z',u='a',v='',w='z')])
    def test_zero_steps_cannot_repeat_without_emission(self):self.assertEqual(self.model(['a'],[dict(id='F',u='a',v='a',w='b')]).query('bb').summary['count'],'1')
    def test_tiny_direct_word_rule_product(self):
        words=['a','b'];rules=[dict(id='F',u='a',v='a',w='b'),dict(id='T',u='a',v='',w='c')];m=self.model(words,rules);options=[dict(id='ID',u='',v='',w='')]+rules;counts=Counter();targets=['','a','b','c','aa','ab','ba','bb','bc']
        # Full word/rule products to conservative2*N+2bound for targetlength<=2.
        for n in range(1,7):
            for sequence in itertools.product(words,repeat=n):
                for choices in itertools.product(options,repeat=n):
                    pending='';output='';valid=True
                    for j,(word,r) in enumerate(zip(sequence,choices)):
                        gap=len(word)-len(pending)-len(r['u'])
                        if gap<0:valid=False;break
                        middle=word[len(pending):len(pending)+gap]
                        if word!=pending+middle+r['u'] or (j==n-1 and r['v']):valid=False;break
                        output+=middle+r['w'];pending=r['v']
                    if valid and output in targets:counts[output]+=1
        for target in targets:self.assertEqual(int(m.query(target).summary['count']),counts[target],target)

if __name__=='__main__':unittest.main()
