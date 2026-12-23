import unittest
from src.corpus.catalogue_metadata import inventory_catalogue
from src.corpus.inert_html_document import DocumentNotReady

class CatalogueMetadataTests(unittest.TestCase):
    def test_exact_institutional_catalogue_title(self):
        self.assertTrue(inventory_catalogue(b'<title>Catalogues and Special Collections | Corpus Christi College Oxford</title>')['identity_qualified'])
    def test_entity_and_whitespace_title_identity_only(self):
        b=b'<title>Catalogues &amp; Special Collections\n | Corpus Christi College Oxford</title>'
        r=inventory_catalogue(b);self.assertTrue(r['identity_qualified']);self.assertEqual(r['decoded']['text'].encode(),b)
    def test_cambridge_not_substituted(self):
        r=inventory_catalogue(b'<title>Catalogues and Special Collections | Corpus Christi College Cambridge</title>')
        self.assertFalse(r['identity_qualified'])
    def test_error_page_with_branding_not_admitted(self):
        self.assertFalse(inventory_catalogue(b'<title>Page not found | Corpus Christi College Oxford</title>')['identity_qualified'])
    def test_challenge_or_missing_title_not_admitted(self):
        for b in [b'<title>Making sure you are not a bot!</title>',b'<p>Corpus Christi College Oxford</p>']:
            self.assertFalse(inventory_catalogue(b)['identity_qualified'])
    def test_strict_encoding_failure_preserved(self):
        with self.assertRaises(DocumentNotReady):inventory_catalogue(b'<title>\xff</title>')
    def test_conflicting_declarations_not_repaired(self):
        with self.assertRaises(DocumentNotReady):inventory_catalogue(b'<meta charset="latin1">','utf-8')
    def test_links_inert_and_no_asset_fetch(self):
        r=inventory_catalogue(b'<title>Catalogues and Special Collections | Corpus Christi College Oxford</title><a href="/catalog">Catalogue</a><script src="x.js">throw Error()</script>')
        self.assertEqual(r['derived']['links'],['/catalog']);self.assertFalse(r['source_execution']);self.assertEqual(len(r['derived']['unfetched_assets']),1)

if __name__=='__main__':unittest.main()
