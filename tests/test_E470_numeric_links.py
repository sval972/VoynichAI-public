import unittest
from decimal import Decimal as D
from tools.E470_numeric_links import links
class WordVectorLinkTests(unittest.TestCase):
    def g(self):return dict(id=1,tokenIdx=4,wordVec=[0,0,D('3.5'),2],token='WITHHELD_LABEL')
    def v(self):return dict(gallowId=1,tokenIdx=4,a=[0,0],e=[D('3.5'),2],token='WITHHELD_LABEL')
    def test_unique_exact(self):self.assertEqual(links([self.g()],[self.v()])[0]['status'],'SUPPORTED_SOURCE_NUMERIC_LINK')
    def test_missing_kept_unknown(self):self.assertEqual(links([self.g()],[])[0]['status'],'UNKNOWN_OR_REFUSED_LINK')
    def test_multiple_not_nearest(self):self.assertEqual(links([self.g()],[self.v(),self.v()])[0]['joint_id_candidate_source_indices'],[0,1])
    def test_endpoint_difference_refused(self):
        v=self.v();v['e']=[4,2];self.assertFalse(links([self.g()],[v])[0]['exact_endpoint_equality'])
    def test_degenerate_and_bool_refused(self):
        g=self.g();g['wordVec']=[0,0,0,0];v=self.v();v['e']=[0,0];self.assertFalse(links([g],[v])[0]['nonzero_vector']);g['wordVec'][0]=True
        with self.assertRaises(ValueError):links([g],[v])
    def test_labels_not_output(self):self.assertNotIn('WITHHELD',str(links([self.g()],[self.v()])))
if __name__=='__main__':unittest.main()
