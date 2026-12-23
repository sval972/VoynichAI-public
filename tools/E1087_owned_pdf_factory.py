from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
from pypdf import PdfWriter
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
path=io.BASE+'/owned/fixture.pdf';io.owned(path);w=PdfWriter()
for text in ['E1087 OWNED FIRST','E1087 UNSELECTED SENTINEL']:
    p=w.add_blank_page(612,792);font=w._add_object(DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')}));p[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})});stream=DecodedStreamObject();stream.set_data(('BT /F1 12 Tf 72 720 Td ('+text+') Tj ET').encode('ascii'));p[NameObject('/Contents')]=w._add_object(stream)
with io.owned(path).open('xb')as f:w.write(f)
io.write(io.BASE+'/owned/fixture_identity.json',dict(path=path,SHA256=io.sha(path),bytes=io.owned(path).stat().st_size,count=2,hand_oracles={'A':'E1087 OWNED FIRST','B':'E1087 OWNED FIRST\n'}));print('E1087 generated owned two-page PDF; zero real source.')
