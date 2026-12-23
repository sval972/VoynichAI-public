import unittest
from tools.E486_derivative_request import request_for
def sample(w=8213,h=7400):return {'@id':'https://example.org/x','width':w,'height':h,'profile':['level2',{'maxWidth':4000,'maxHeight':4000}]},dict(service={'@id':'https://example.org/x'},image_url='https://example.org/x',image_dimensions=[w,h])
class TestRequest(unittest.TestCase):
 def test_valid(self):
  a,b=sample();self.assertEqual(request_for(a,b)['allowed_heights'],[3604,3605])
 def test_portrait_refuse(self):
  a,b=sample(5000,7000)
  with self.assertRaises(ValueError):request_for(a,b)
 def test_no_enlarge(self):
  a,b=sample(2000,1000)
  with self.assertRaises(ValueError):request_for(a,b)
 def test_limit(self):
  a,b=sample();a['profile'][1]['maxWidth']=3999
  with self.assertRaises(ValueError):request_for(a,b)
