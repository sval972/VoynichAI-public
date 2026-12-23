import unittest
from src.corpus.explicit_listing_columns import parse_columns
def row(identity='abcdefghij',column='1',label='Size: 57 KB'):
    return '<table><tr role="row" data-target="doc" data-id="'+identity+'"><td data-column-id="'+column+'"><div aria-label="'+label+'">text</div></td></tr></table>'
class Cases(unittest.TestCase):
    def test_size_literal(self):self.assertEqual(parse_columns(row())[0]['columns'][0]['labels'][0]['value'],'Size: 57 KB')
    def test_date_separate(self):self.assertEqual(parse_columns(row(column='2',label='Modified today'))[0]['columns'][0]['column_id'],'2')
    def test_rows_not_merged(self):self.assertEqual([r['doc_id'] for r in parse_columns(row()+row('otherid000'))],['abcdefghij','otherid000'])
    def test_entities(self):self.assertEqual(parse_columns(row(label='Size &amp; uncertainty'))[0]['columns'][0]['labels'][0]['value'],'Size & uncertainty')
    def test_script_fake_ignored(self):self.assertEqual(parse_columns('<script>"'+row()+'"</script>'),[])
    def test_duplicate_id_refused(self):
        with self.assertRaises(ValueError):parse_columns(row().replace('data-id="abcdefghij"','data-id="abcdefghij" data-id="other"'))
    def test_duplicate_label_refused(self):
        with self.assertRaises(ValueError):parse_columns(row().replace('aria-label="Size: 57 KB"','aria-label="A" aria-label="B"'))
    def test_unclosed_refused(self):
        with self.assertRaises(ValueError):parse_columns(row()[:-19])
if __name__=='__main__':unittest.main()
