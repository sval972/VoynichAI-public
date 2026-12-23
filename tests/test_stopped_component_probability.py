from fractions import Fraction as F
from itertools import product
import unittest
from src.statistics.stopped_component_probability import StoppedComponentProbability as Model, posterior
from tools.E266_control_spec import A,B,RENAMED_A,BOOK,DUP_ROWS,DUP_BOOK

UNIQUE={'a':['x'],'b':['y'],'aa':['z'],'ab':['w'],'ba':['v'],'bb':['u']}

class StoppedTests(unittest.TestCase):
    def test_empty(self):self.assertEqual(Model(A,BOOK).probability(''),F(1,5))
    def test_empty_path(self):self.assertEqual(Model(A,BOOK).analyze('')['viterbi_path'],())
    def test_empty_length(self):self.assertEqual(Model(A,BOOK).analyze('')['length_posterior'],{0:F(1)})
    def test_terminal_single_cancels_arity(self):
        for rho in (F(),F(1,4),F(1),F(3,4)):self.assertEqual(Model(A,UNIQUE,rho).probability('x'),F(3,25))
    def test_terminal_pair(self):self.assertEqual(Model(A,UNIQUE,F(1,4)).probability('z'),F(9,500))
    def test_internal_single(self):self.assertEqual(Model(A,UNIQUE,F(1,4)).probability('xx'),F(3,500))
    def test_two_segment_sum(self):
        for rho in (F(),F(1,4),F(1)):self.assertEqual(Model(A,UNIQUE,rho).probability('xx')+Model(A,UNIQUE,rho).probability('z'),F(3,125))
    def test_kernel_rows(self):
        for ctx in A:self.assertEqual(sum(r[-1] for r in Model(A,BOOK).kernel(ctx)),1)
    def test_frontiers(self):self.assertTrue(all(r['combined']==1 for r in Model(A,BOOK).stopped_frontier(6)))
    def test_frontier_empty(self):self.assertEqual(Model(A,BOOK).stopped_frontier(0),[])
    def test_negative_steps(self):
        with self.assertRaises(ValueError):Model(A,BOOK).stopped_frontier(-1)
    def test_invalid_rows_sum(self):
        rows={c:dict(r) for c,r in A.items()};rows['a']['a']=F(2,5)
        with self.assertRaises(ValueError):Model(rows,BOOK)
    def test_eos_positive(self):
        rows={c:dict(r) for c,r in A.items()};rows['a']['a']+=rows['a']['$'];rows['a']['$']=F()
        with self.assertRaises(ValueError):Model(rows,BOOK)
    def test_negative_row(self):
        rows={c:dict(r) for c,r in A.items()};rows['a']['a']=F(-1,5);rows['a']['b']=F(1)
        with self.assertRaises(ValueError):Model(rows,BOOK)
    def test_incomplete_book(self):
        book=dict(BOOK);del book['aa']
        with self.assertRaises(ValueError):Model(A,book)
    def test_empty_codeword(self):
        book=dict(BOOK);book['aa']=['']
        with self.assertRaises(ValueError):Model(A,book)
    def test_empty_options(self):
        book=dict(BOOK);book['aa']=[]
        with self.assertRaises(ValueError):Model(A,book)
    def test_bad_key(self):
        with self.assertRaises(ValueError):Model(A,BOOK,key=('a','a'))
    def test_bad_rho(self):
        for rho in (F(-1,4),F(5,4)):
            with self.assertRaises(ValueError):Model(A,BOOK,rho)
    def test_unsupported(self):self.assertEqual(Model(A,BOOK).analyze('z')['evidence'],0)
    def test_unsupported_no_mode(self):self.assertIsNone(Model(A,BOOK).analyze('z')['viterbi_text'])
    def test_duplicate_option_count(self):self.assertEqual(Model(DUP_ROWS,DUP_BOOK,F(1)).analyze('xx')['positive_labelled_paths'],3)
    def test_duplicate_evidence(self):self.assertEqual(Model(DUP_ROWS,DUP_BOOK,F(1)).probability('xx'),F(4,25))
    def test_duplicate_path_string_mode(self):
        m=Model(DUP_ROWS,DUP_BOOK,F(1));self.assertEqual(m.analyze('xx')['viterbi_text'],'b');self.assertEqual(m.joint_text_probability('xx','a'),F(1,10));self.assertEqual(m.joint_text_probability('xx','b'),F(3,50))
    def test_knowntext_invalid(self):self.assertEqual(Model(A,BOOK).joint_text_probability('x','c'),0)
    def test_knowntext_empty(self):
        m=Model(A,BOOK);self.assertEqual(m.joint_text_probability('',''),F(1,5));self.assertEqual(m.joint_text_probability('x',''),0)
    def test_all_text_mass(self):
        m=Model(A,BOOK)
        for x in ('x','xy','xx'):
            self.assertEqual(sum((m.joint_text_probability(x,''.join(t)) for size in range(2*len(x)+1) for t in product('ab',repeat=size)),F()),m.probability(x))
    def test_length_bound(self):
        for x in ('x','xy','xx','xyyx'):
            m=Model(A,BOOK);r=m.analyze(x);self.assertTrue(all(1<=k<=2*len(x) for k in r['length_mass']));self.assertEqual(sum(r['length_posterior'].values()),1)
    def test_rename_evidence(self):
        for x in ('','x','y','xyyx'):
            self.assertEqual(sum(Model(A,BOOK,key=k).probability(x) for k in (('a','b'),('b','a'))),sum(Model(RENAMED_A,BOOK,key=k).probability(x) for k in (('a','b'),('b','a'))))
    def test_posterior_normalization(self):self.assertEqual(sum(r['posterior'] for r in posterior([('A',('a','b'),Model(A,BOOK)),('B',('a','b'),Model(B,BOOK))],'xy')['entries']),1)
    def test_unsupported_posterior(self):
        r=posterior([('A',('a','b'),Model(A,BOOK))],'z');self.assertFalse(r['supported']);self.assertIsNone(r['entries'][0]['posterior'])

if __name__=='__main__':unittest.main()
