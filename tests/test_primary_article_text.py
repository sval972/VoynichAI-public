import unittest
from src.corpus.primary_article_text import extract
class Cases(unittest.TestCase):
    def test_outside_ignored(self):self.assertEqual(extract('nav<div class="entry-content"><p>Article</p></div>footer'),'Article')
    def test_script_style_not_executed(self):self.assertEqual(extract('<div class="entry-content">Text<script>fake()</script><style>hidden</style></div>'),'Text')
    def test_entities_retained_view(self):self.assertEqual(extract('<div class="entry-content">A&amp;B</div>'),'A&B')
    def test_multiple_refused(self):
        with self.assertRaises(ValueError):extract('<div class="entry-content">A</div><div class="entry-content">B</div>')
if __name__=='__main__':unittest.main()
