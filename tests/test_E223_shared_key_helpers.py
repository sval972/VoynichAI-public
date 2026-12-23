import unittest
from collections import Counter
from tools.E223_shared_key_helpers import validate_request,hidden_key,initial_keys
from src.statistics.exact_ngram_key import count_streams

class Tests(unittest.TestCase):
    def request(self):return dict(request_id='0'*24,language='EN',streams=[[0]*120])
    def test_ledger_refused(self):
        r=self.request();r['truth_key']=list(range(23))
        with self.assertRaises(ValueError):validate_request(r)
    def test_lengths_refused(self):
        for streams in ([],[[0]*119],[[0]*120]*2,[[True]*120]):
            r=self.request();r['streams']=streams
            with self.assertRaises(ValueError):validate_request(r)
    def test_pool_boundary(self):
        r=self.request();r['streams']=[[0]*120,[1]*120,[2]*120,[3]*120];validate_request(r);c=count_streams(r['streams'],23,3)
        self.assertEqual(sum(v for t,v in c.items() if len(t)==1),4);self.assertEqual(sum(v for t,v in c.items() if len(t)==3),472);self.assertNotIn((0,0,1),c)
    def test_hidden_inverse(self):
        for lang in ('LA','EN'):
            for rep in range(4):
                p,k=hidden_key(lang,rep);self.assertEqual([k[i] for i in p],list(range(23)))
    def test_same_starts_shuffle(self):
        short=[i%23 for i in range(120)];self.assertEqual(initial_keys(short,'EN',0,list(range(23))),initial_keys(short[::-1],'EN',0,list(range(23))))
    def test_starts_complete_deterministic(self):
        a=initial_keys([0]*120,'LA',3,list(range(23)));self.assertEqual(a,initial_keys([0]*120,'LA',3,list(range(23))));self.assertTrue(all(sorted(k)==list(range(23)) for k in a))

if __name__=='__main__':unittest.main()
