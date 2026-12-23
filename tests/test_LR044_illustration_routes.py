import unittest
from tools.LR044_illustration_routes import routes
class RoutesTests(unittest.TestCase):
    base='https://sites.exeter.ac.uk/medievalstudies/guide/'
    def test_relative(self):
        d=routes('minims <img src="../a.png"> compression <img src="/b.jpg">',self.base);self.assertEqual([s['url'] for s in d['selected']],['https://sites.exeter.ac.uk/medievalstudies/a.png','https://sites.exeter.ac.uk/b.jpg'])
    def test_external_and_data(self):
        d=routes('minims <img src="https://other.edu/a.png"><img src="data:image/png;base64,a">',self.base);self.assertEqual(d['selected'],[])
    def test_duplicate_avoided(self):
        d=routes('minims compression <img src="/a.png">',self.base);self.assertEqual(len(d['selected']),1)
    def test_script_not_context(self):
        self.assertEqual(routes('<script>minims</script><img src="/a.png">',self.base)['selected'],[])
    def test_source_variants_retained(self):
        d=routes('minims <img src="/a.png" srcset="/a-small.png 200w, /a.png 800w" alt="worked example">',self.base);self.assertIn('srcset',d['selected'][0]['attributes'])
    def test_document_order(self):
        d=routes('minims<img src="/a.png"><img src="/b.png">compression<img src="/c.png">',self.base);self.assertEqual([s['image_index'] for s in d['selected']],[0,2])
if __name__=='__main__':unittest.main()
