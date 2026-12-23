import unittest,copy
from src.models.constrained_type_request import make_request
class RequestTests(unittest.TestCase):
 def fixture(self):
  a=sorted('אבגדהךםןףץ');return dict(alphabet=a,fit_words=[dict(word='אך',count=5),dict(word='בם',count=3),dict(word='גף',count=2)],cipher_bags=[dict(counts=[[0,1],[5,1]],weight=7),dict(counts=[[1,1],[6,1]],weight=4)],settings={'steps':50000})
 def test_source_preserved(self):
  r=self.fixture();before=copy.deepcopy(r);make_request(r,cipher_set=list(range(5)),branch=0);self.assertEqual(r,before)
 def test_partition_and_weights(self):
  r=make_request(self.fixture(),cipher_set=list(range(5)),branch=0);self.assertTrue(all(b['weight']==1 for b in r['cipher_bags']));self.assertTrue(all({key[i] for i in range(5)}==set(r['partition']['plain']) for key in r['initial_keys']))
 def test_frequency_groups(self):
  source=self.fixture();r=make_request(source,cipher_set=list(range(5)),branch=0);self.assertEqual(source['alphabet'][r['initial_keys'][0][0]],'ך');self.assertEqual(source['alphabet'][r['initial_keys'][0][5]],'א')
 def test_seeded(self):self.assertEqual(make_request(self.fixture(),cipher_set=list(range(5)),branch=2),make_request(self.fixture(),cipher_set=list(range(5)),branch=2))
