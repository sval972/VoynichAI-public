import unittest
from tools.E434_static_viewer_refs import candidate_scripts,image_literals
class Fixtures(unittest.TestCase):
    def test_same_origin(self):self.assertEqual(candidate_scripts('https://a.test/x.html','<script src="/b.js"></script>')['selected'],['https://a.test/b.js'])
    def test_external_rejected(self):self.assertFalse(candidate_scripts('https://a.test/x.html','<script src="https://b.test/b.js"></script>')['selected'])
    def test_max_two(self):self.assertEqual(len(candidate_scripts('https://a.test/x',''.join('<script src="/'+str(i)+'.js"></script>' for i in range(4)))['selected']),2)
    def test_deduplicate(self):self.assertEqual(len(candidate_scripts('https://a.test/x','<script src="b.js"></script><script src="b.js"></script>')['selected']),1)
    def test_inline_not_executed(self):self.assertEqual(candidate_scripts('https://a.test/x','<script>throw Error("bad");</script>')['inline_script_chunks'],1)
    def test_image_literals_only(self):self.assertEqual(image_literals('let a="paper.jpg"; let b="secret-reading"; let c="https://collections.library.yale.edu/id/1";'),['https://collections.library.yale.edu/id/1','paper.jpg'])
if __name__=='__main__':unittest.main()
