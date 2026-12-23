import unittest
from src.corpus.jats_source_trace import parse_jats,identity_matches

def doc(title='Example title 1300-1458',ids=None,body='<p> a <italic>b</italic> c </p>'):
    ids='<article-id pub-id-type="pmc">999999</article-id><article-id pub-id-type="doi">10.example/test</article-id>' if ids is None else ids
    return ('<article><front><article-meta>'+ids+'<title-group><article-title>'+title+'</article-title></title-group></article-meta></front><body>'+body+'</body></article>').encode()
class TestJATSSourceTrace(unittest.TestCase):
    def test_identity(self):self.assertTrue(identity_matches(parse_jats(doc()),'PMC999999','10.example/test','Example title 1300-1458'))
    def test_dash_identity_only(self):
        r=parse_jats(doc('Example title 1300–1458'));self.assertTrue(identity_matches(r,'PMC999999','10.example/test','Example title 1300-1458'));self.assertIn('–',r['title'])
    def test_prefix_identity(self):self.assertTrue(identity_matches(parse_jats(doc(ids='<article-id pub-id-type="pmcid">PMC999999</article-id><article-id pub-id-type="doi">10.example/test</article-id>')),'PMC999999','10.example/test','Example title 1300-1458'))
    def test_wrong_id(self):self.assertFalse(identity_matches(parse_jats(doc()),'PMC888888','10.example/test','Example title 1300-1458'))
    def test_reference_id_not_front(self):
        r=parse_jats(doc(ids='<article-id pub-id-type="pmc">999999</article-id>',body='<article-id pub-id-type="doi">10.example/test</article-id>'))
        self.assertFalse(identity_matches(r,'PMC999999','10.example/test','Example title 1300-1458'))
    def test_whitespace_nodes(self):
        r=parse_jats(doc());p=[n for n in r['text_nodes'] if '/body[' in n['path']]
        self.assertEqual([n['value'] for n in p],[' a ','b',' c '])
    def test_unicode(self):self.assertIn('ערער α',parse_jats(doc(body='<p>ערער α</p>'))['paragraphs'][0]['value'])
    def test_figure_caption(self):
        r=parse_jats(doc(body='<fig id="f"><label>Fig 1</label><caption><p>fictional f999, label X</p></caption></fig>'))
        self.assertEqual(r['figures'][0]['captions'],['fictional f999, label X'])
    def test_external_doctype_recorded_not_loaded(self):
        r=parse_jats(b'<!DOCTYPE article SYSTEM "https://invalid/not-fetched.dtd">'+doc())
        self.assertEqual(r['doctype_declarations'][0]['system_id'],'https://invalid/not-fetched.dtd');self.assertFalse(r['external_entities_or_documents_loaded'])
    def test_internal_subset_rejected(self):
        with self.assertRaises(ValueError):parse_jats(b'<!DOCTYPE article [<!ENTITY x "y">]>'+doc())
    def test_undefined_entity_rejected(self):
        with self.assertRaises(Exception):parse_jats(doc(body='<p>&undefined;</p>'))
    def test_malformed(self):
        with self.assertRaises(Exception):parse_jats(b'<article>')
    def test_duplicate_front(self):
        with self.assertRaises(ValueError):parse_jats(doc().replace(b'</front>',b'</front><front/>'))
    def test_metadata_permission(self):
        raw=doc().replace(b'</article-meta>',b'<permissions><copyright-statement>Owner</copyright-statement><license license-type="test"><license-p>Stated only</license-p></license></permissions></article-meta>')
        r=parse_jats(raw);self.assertEqual(r['licenses'][0]['value'],'Stated only');self.assertEqual(r['copyright_statements'],['Owner'])
    def test_metadata_authors(self):
        raw=doc().replace(b'</article-meta>',b'<contrib-group><contrib contrib-type="author"><name><surname>Fiction</surname><given-names>A</given-names></name></contrib></contrib-group></article-meta>')
        self.assertEqual(parse_jats(raw)['authors'][0]['surnames'],['Fiction'])

if __name__=='__main__':unittest.main()
