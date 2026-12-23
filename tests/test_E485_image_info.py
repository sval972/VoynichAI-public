import unittest
from tools.E485_image_info import validate_info
def fixture():return {'@id':'https://example.org/x','width':10,'height':20},dict(service={'@id':'https://example.org/x','@context':'http://iiif.io/api/image/2/context.json'},image_url='https://example.org/x',image_dimensions=[10,20])
class TestInfo(unittest.TestCase):
 def test_valid(self):
  a,b=fixture();self.assertEqual(validate_info(a,b)['decoded_pixels'],200)
 def test_id(self):
  a,b=fixture();a['@id']='https://example.org/y'
  with self.assertRaises(ValueError):validate_info(a,b)
 def test_dimension(self):
  a,b=fixture();a['width']=11
  with self.assertRaises(ValueError):validate_info(a,b)
 def test_bool(self):
  a,b=fixture();a['width']=True
  with self.assertRaises(ValueError):validate_info(a,b)
 def test_restriction(self):
  a,b=fixture();a['profile']=['level1',{'maxArea':199}]
  with self.assertRaises(ValueError):validate_info(a,b)
 def test_pixel_cap(self):
  a,b=fixture();a['width']=120000001;a['height']=1;b['image_dimensions']=[120000001,1]
  with self.assertRaises(ValueError):validate_info(a,b)
