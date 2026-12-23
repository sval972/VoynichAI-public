import unittest
from src.corpus.xml_trace import parse_traced_xml,parse_wadl

def doc(inner='',base='https://example.invalid/'):
    return ('<application xmlns="http://wadl.dev.java.net/2009/02"><resources base="'+base+'">'+inner+'</resources></application>').encode()
class TestXMLTrace(unittest.TestCase):
    def test_root(self):self.assertEqual(parse_wadl(doc())['bases'],['https://example.invalid/'])
    def test_nested_paths(self):
        r=parse_wadl(doc('<resource path="{id}"><resource path="fullTextXML"><method name="GET"/></resource></resource>'))
        self.assertEqual(r['fulltext_xml_candidates'][0]['joined_path'],'{id}/fullTextXML')
    def test_method_preserved(self):
        r=parse_wadl(doc('<resource path="x"><method name="POST" id="m"/></resource>'))
        self.assertEqual(r['resources'][0]['methods'][0]['attributes'],{'name':'POST','id':'m'})
    def test_unicode(self):
        root,rows=parse_traced_xml('<article><p>ערער α</p></article>'.encode())
        self.assertEqual(rows[0]['value'],'ערער α')
    def test_whitespace_tail(self):
        _,rows=parse_traced_xml(b'<a> x <b>y</b> z </a>')
        self.assertEqual([(r['kind'],r['value']) for r in rows],[('text',' x '),('text','y'),('tail',' z ')])
    def test_wrong_root(self):
        with self.assertRaises(ValueError):parse_wadl(b'<article/>')
    def test_malformed(self):
        with self.assertRaises(Exception):parse_traced_xml(b'<article>')
    def test_doctype_rejected(self):
        with self.assertRaises(ValueError):parse_traced_xml(b'<!DOCTYPE a SYSTEM "https://invalid"><a/>')
    def test_entity_rejected(self):
        with self.assertRaises(ValueError):parse_traced_xml(b'<!ENTITY x "y"><a/>')
    def test_ambiguous_routes(self):
        r=parse_wadl(doc('<resource path="a/fullTextXML"><method name="GET"/></resource><resource path="b/fullTextXML"><method name="GET"/></resource>'))
        self.assertEqual(r['route_status'],'NOTREADY')
    def test_unknown_namespace(self):
        with self.assertRaises(ValueError):parse_wadl(b'<application xmlns="urn:other"/>')
    def test_pointers_not_requests(self):
        r=parse_wadl(doc('<resource path="image.jpg"><doc>https://invalid/image.jpg</doc></resource>'))
        self.assertTrue(r['no_external_resource_fetched']);self.assertEqual(r['resources'][0]['docs'],['https://invalid/image.jpg'])

if __name__=='__main__':unittest.main()
