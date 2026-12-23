from pathlib import Path
import sys,unittest,json
sys.path.insert(0,str(Path('environments/E560_pypdf610').resolve()))
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject,NameObject,NumberObject,ArrayObject,IndirectObject
from src.corpus.font_outline_identity import cid_width
class Tests(unittest.TestCase):
    def make(self,w):
        writer=PdfWriter();ref=writer._add_object(w);desc=DictionaryObject({NameObject('/W'):ref});return writer,desc
    def test_root_indirect_array(self):
        writer,desc=self.make(ArrayObject([NumberObject(3),ArrayObject([NumberObject(200),NumberObject(250)])]));self.assertIsInstance(desc.get('/W'),IndirectObject);resolved=desc['/W'];self.assertEqual(cid_width(4,resolved,1000),250)
    def test_indirect_array_json_metadata(self):
        writer,desc=self.make(ArrayObject([NumberObject(3),NumberObject(5),NumberObject(250)]));self.assertEqual(json.loads(json.dumps(desc['/W'])),[3,5,250]);self.assertEqual(cid_width(4,desc['/W'],1000),250)
if __name__=='__main__':unittest.main()
