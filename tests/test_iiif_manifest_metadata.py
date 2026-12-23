import unittest
from copy import deepcopy
from src.corpus.iiif_manifest_metadata import parse_manifest,label_values

def v2(label='f.106v'):
    return {'@type':'sc:Manifest','@id':'manifest','license':'declared-only',
            'sequences':[{'canvases':[{'@type':'sc:Canvas','@id':'canvas','label':label,
              'images':[{'resource':{'@type':'dctypes:Image','@id':'https://invalid/image.jpg'}}]}]}]}
def v3(label=None):
    return {'type':'Manifest','id':'manifest','items':[{'type':'Canvas','id':'canvas','label':{'en':['106v']} if label is None else label,
      'items':[{'type':'AnnotationPage','items':[{'body':[{'type':'Image','id':'https://invalid/image.jpg'},{'type':'TextualBody','value':'caption not species'}]}]}]}]}

class TestIIIFManifestMetadata(unittest.TestCase):
    def test_v2(self):self.assertEqual(parse_manifest(v2())['version'],2)
    def test_v3(self):self.assertEqual(parse_manifest(v3())['version'],3)
    def test_language_map(self):self.assertEqual(label_values({'en':['one'],'none':['two']}),['one','two'])
    def test_missing_label(self):self.assertEqual(parse_manifest(v2(None))['target_status'],'NOTREADY')
    def test_exact_prefix(self):self.assertEqual(parse_manifest(v2(' Fol. 106V '))['target_matches'],[0])
    def test_no_substring_match(self):self.assertEqual(parse_manifest(v2('106v detail'))['target_matches'],[])
    def test_duplicate_target(self):
        d=v2();d['sequences'][0]['canvases']*=2
        self.assertEqual(parse_manifest(d)['target_status'],'NOTREADY')
    def test_image_pointer_not_text(self):
        r=parse_manifest(v3());self.assertEqual(len(r['canvases'][0]['image_bodies']),1)
        self.assertEqual(r['canvases'][0]['text_bodies'][0]['value'],'caption not species')
    def test_rights_preserved(self):self.assertEqual(parse_manifest(v2())['source_statements']['license'],'declared-only')
    def test_wrong_root(self):
        with self.assertRaises(ValueError):parse_manifest([])
    def test_wrong_sequence(self):
        d=v2();d['sequences']*=2
        with self.assertRaises(ValueError):parse_manifest(d)
    def test_bad_map(self):
        with self.assertRaises(ValueError):label_values({'en':'bad'})
    def test_noncanvas(self):
        d=v3();d['items'][0]['type']='Collection'
        with self.assertRaises(ValueError):parse_manifest(d)
    def test_no_id(self):
        d=v3();del d['items'][0]['id']
        with self.assertRaises(ValueError):parse_manifest(d)

if __name__=='__main__':unittest.main()
