import unittest,json,html
from tools.E399_metadata_parser import parse
URL='https://example.test/resolve/main/train/a.parquet';REV='a'*40
def page(obj):return '<div data-props="'+html.escape(json.dumps(obj),quote=True)+'"></div>'
def good():return dict(branch=dict(name='main',targetCommit=REV),fileSize=123,downloadUrl=URL,requireAuth=False)
class Tests(unittest.TestCase):
    def test_valid(self):self.assertEqual(parse(page(good()),URL,REV)['readiness'],'READY_AS_STATED')
    def test_missing(self):self.assertEqual(parse('',URL)['readiness'],'NOT_READY')
    def test_conflict_revision(self):
        with self.assertRaises(ValueError):parse(page(good()),URL,'b'*40)
    def test_conflict_size(self):
        with self.assertRaises(ValueError):parse(page(good())+page(dict(fileSize=124)),URL)
    def test_foreign_route(self):
        with self.assertRaises(ValueError):parse(page(good()),URL+'x')
    def test_auth_required(self):
        x=good();x['requireAuth']=True;self.assertEqual(parse(page(x),URL)['readiness'],'NOT_READY')
    def test_nonmain_revision_excluded(self):
        x=good();x['other']=dict(name='parquet',targetCommit='b'*40);self.assertEqual(parse(page(x),URL)['values']['revision'],REV)
if __name__=='__main__':unittest.main()
