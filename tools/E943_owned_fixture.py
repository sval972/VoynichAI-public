from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E943_io as io
from pypdf import PdfWriter
from pypdf.generic import NameObject,DictionaryObject,DecodedStreamObject
mode,path=sys.argv[1:];assert io.local(path).is_relative_to(R/(io.BASE+'/qualification'))and mode in ['positive','negative','many','short','encrypted']
writer=PdfWriter();font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')});fontref=writer._add_object(font)
for n in range(4 if mode=='short'else 5):
 page=writer.add_blank_page(width=600,height=800);page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):fontref})})
 heading=['I. INTRODUCTION','II. DATASET','III. METHODS','IV. EVALUATION MEASURES','V. RESULTS'][n]
 if mode=='negative':heading='I. INTRODUCTION'
 lines=[heading,'Owned body not for human display.']
 if mode=='many':lines=['I. INTRODUCTION','II. DATASET','III. METHODS']
 stream=DecodedStreamObject();stream.set_data(('BT /F1 10 Tf 1 0 0 1 20 780 Tm 14 TL '+' '.join('('+s+') Tj T*'for s in lines)+' ET').encode('ascii'));page[NameObject('/Contents')]=writer._add_object(stream)
if mode=='encrypted':writer.encrypt('OWNED_PASSWORD')
with io.local(path).open('xb')as f:writer.write(f)
print('Owned five-page PDF fixture created; no actual source or image.')
