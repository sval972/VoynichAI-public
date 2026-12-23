import unittest
from src.corpus.inert_html_document import decode_document, parse_inert, DocumentNotReady


class InertDocumentTests(unittest.TestCase):
    def test_exact_utf8_and_line_endings(self):
        body='<p>εἰς\r\nLatin\rtext</p>'.encode('utf-8')
        result=decode_document(body)
        self.assertEqual(result['text'].encode('utf-8'), body)
        self.assertTrue(result['raw_bytes_reencode_identically'])

    def test_declared_latin1(self):
        body=b'<meta charset="ISO-8859-1"><p>f\xfcr</p>'
        result=decode_document(body)
        self.assertEqual(result['encoding'], 'iso8859-1')
        self.assertIn('für',result['text'])
        self.assertEqual(result['text'].encode('latin1'),body)

    def test_aliases_do_not_conflict(self):
        result=decode_document(b'<meta charset="UTF8">','utf-8')
        self.assertEqual(result['encoding'],'utf-8')

    def test_conflicting_http_and_meta_refused(self):
        with self.assertRaises(DocumentNotReady):
            decode_document(b'<meta charset="windows-1252">','utf-8')

    def test_conflicting_xml_and_meta_refused(self):
        with self.assertRaises(DocumentNotReady):
            decode_document(b'<?xml version="1.0" encoding="utf-8"?><meta charset="latin1">')

    def test_undeclared_invalid_utf8_not_repaired(self):
        with self.assertRaises(DocumentNotReady):decode_document(b'<p>f\xfcr</p>')

    def test_http_equiv_charset(self):
        r=decode_document(b'<meta http-equiv="Content-Type" content="text/html; charset=windows-1252"><p>\x80</p>')
        self.assertIn('€',r['text'])

    def test_unknown_codec_refused(self):
        with self.assertRaises(DocumentNotReady):decode_document(b'<meta charset="made-up-codec">')

    def test_script_style_assets_never_executed(self):
        source='<p>A&amp;B</p><script src="evil.js">throw Error("bad")</script><style>display:none</style><a href="entry.htm">word</a><img src="sign.gif">'
        r=parse_inert(source)
        self.assertEqual(''.join(r['text_nodes']),'A&Bword')
        self.assertEqual(r['links'],['entry.htm'])
        self.assertEqual(len(r['unfetched_assets']),2)
        self.assertFalse(r['source_execution'])


if __name__=='__main__':unittest.main()
