import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.analyze_terminal_trace import parse,summaries
# Two candidates in one proposal; the exact-fit second candidate overshoots by separator.
BASE="""L\t1\t6\tfalse\tfalse
C\t1\t1\t1\t0\t2\tar\t6\t0\t0
D\t1\t1\tar
A\t1\t1\t1\tar\t2\t4
C\t1\t2\t1\t1\t2\tchor\t4\t2\t1
T\t1\t2\tor\tom\tch,or
U\t1\t2\tch,om\t4\ttrue
D\t1\t2\tchom
A\t1\t2\t2\tchom\t7\t-1
E\t1\t2\t7\t6\tar chom
"""
class Tests(unittest.TestCase):
 def test_link_and_overshoot(self):
  ls,cs=parse(BASE);self.assertEqual(ls[0]['overshoot'],1);self.assertTrue(cs[1]['direct_m']);self.assertEqual(cs[1]['position'],'last');self.assertTrue(cs[1]['exact_fit_trigger'])
 def test_short_line_exclusion(self):
  ls,cs=parse(BASE);s=summaries(ls,cs);self.assertEqual(s['panels'][0]['majority_prediction'],'unassessable');self.assertEqual(s['panels'][1]['majority_prediction'],'passed')
 def test_tampered_id(self):
  with self.assertRaises(AssertionError):parse(BASE.replace('D\t1\t2','D\t1\t3'))
 def test_tampered_mapping(self):
  with self.assertRaises(AssertionError):parse(BASE.replace('or\tom\tch,or','or\tam\tch,or'))
 def test_rejection(self):
  text=BASE.replace('ch,om\t4\ttrue','ch,ch,om\t6\ttrue').replace('D\t1\t2\tchom','D\t1\t2\tchchom').replace('A\t1\t2\t2\tchom\t7\t-1','X\t1\t2\tchchom\t4').replace('E\t1\t2\t7\t6\tar chom','E\t1\t1\t2\t6\tar')
  ls,cs=parse(text);self.assertFalse(cs[1]['accepted']);self.assertFalse(cs[1]['direct_m'])
 def test_continued_writing(self):
  text=BASE.replace('L\t1\t6','L\t1\t8').replace('ar\t6\t0','ar\t8\t0').replace('ar\t2\t4','ar\t2\t6').replace('chor\t4\t2','chchor\t6\t2').replace('ch,or','ch,ch,or')
  text=text.replace('chom\t7\t-1','chom\t7\t1').replace('E\t1\t2\t7\t6\tar chom','C\t1\t3\t2\t0\t1\tr\t1\t7\t2\nT\t1\t3\tr\tr\tr\nU\t1\t3\tr\t1\tfalse\nD\t1\t3\tr\nA\t1\t3\t3\tr\t9\t-1\nE\t1\t3\t9\t8\tar chom r')
  ls,cs=parse(text);self.assertTrue(cs[1]['direct_m']);self.assertEqual(cs[1]['position'],'nonlast')
 def test_incomplete(self):
  with self.assertRaises(AssertionError):parse(BASE.rsplit('E\t',1)[0])
if __name__=='__main__':unittest.main()
