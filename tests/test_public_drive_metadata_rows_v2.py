import unittest
from src.corpus.public_drive_metadata_rows_v2 import parse,folio_tokens

def row(identity='abcdefghij01',name='f001r.tif',label='f001r.tif TIFF image',extra=''):
    return '<div role="row" data-target="doc" data-id="'+identity+'"><td data-column-id="16"><div data-id="'+identity+'"><div class="JxSEve" aria-label="'+label+'">'+name+'</div></div>'+extra+'</td></div>'

class Cases(unittest.TestCase):
    def test_root_folder_scope(self):
        r=parse(row(name='A',label='A Shared folder'))[0];self.assertEqual(r['status'],'SAFE_OBSERVED_DOCUMENT_METADATA');self.assertEqual(r['kind'],'FOLDER_LABEL');self.assertEqual(r['doc_id'],'abcdefghij01')
    def test_conflicting_id_refused(self):self.assertEqual(parse(row(extra='<div data-id="otherid0001"></div>'))[0]['status'],'REFUSED_METADATA_ROW')
    def test_other_row_id_not_joined(self):self.assertEqual([r['doc_id'] for r in parse(row()+row(identity='abcdefghij02'))],['abcdefghij01','abcdefghij02'])
    def test_script_markup_ignored(self):self.assertEqual(len(parse('<script>var x=\''+row()+'\';</script>'+row())),1)
    def test_entities_preserved_with_raw_tag(self):
        r=parse(row(name='A&amp;B f1r.tif',label='A&amp;B f1r.tif TIFF image'))[0];self.assertEqual(r['raw_name_text'],'A&B f1r.tif');self.assertIn('&amp;',r['raw_name_nodes'][0]['raw_start_tag'])
    def test_folio_identity_conflict(self):
        r=parse(row(name='f1r.tif',label='f2r.tif TIFF image'))[0];self.assertFalse(r['f1r_identity_candidate']);self.assertEqual(r['derived_pages'],['f1r','f2r'])
    def test_exact_page_and_panel_boundaries(self):
        self.assertEqual([r['derived_page'] for r in folio_tokens('f011r f1r1 F001R')],['f11r','f1r1','f1r'])
    def test_unclosed_or_duplicate_name_refused(self):
        self.assertEqual(parse(row()[:-6])[0]['status'],'REFUSED_METADATA_ROW');self.assertEqual(parse(row(extra='<div class="JxSEve" aria-label="B">B</div>'))[0]['status'],'REFUSED_METADATA_ROW')

    def test_date_size_columns_not_names(self):
        text=row().replace('</td></div>','</td><td data-column-id="2"><div class="JxSEve" aria-label="Modified today">today</div></td><td data-column-id="1"><div class="JxSEve" aria-label="Size: 57 KB">57 KB</div></td></div>')
        self.assertEqual(parse(text)[0]['raw_name_text'],'f001r.tif')
    def test_name_class_without_name_column_refuses(self):
        self.assertEqual(parse(row().replace('data-column-id="16"','data-column-id="2"'))[0]['status'],'REFUSED_METADATA_ROW')

if __name__=='__main__':unittest.main()

