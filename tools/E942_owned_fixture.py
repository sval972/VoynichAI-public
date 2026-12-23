"""Owned synthetic scientific test PDFs; no actual source is opened."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
from pypdf import PdfWriter
from pypdf.generic import NameObject,DictionaryObject,DecodedStreamObject
mode,path=sys.argv[1:];assert io.local(path).is_relative_to(R/(io.BASE+'/qualification'));r=io.read(io.REG)
writer=PdfWriter();page=writer.add_blank_page(width=600,height=800)
font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')});page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
lines=[r['target_title']]+r['target_author_literals']+['Owned synthetic abstract.','I. INTRODUCTION','OWNED CLOSED FOLLOWING BODY']
if mode=='negative':lines[0]='Different owned title'
if mode=='missing_heading':lines.remove('I. INTRODUCTION')
if mode=='long_prefix':lines=['X'*80]*60+lines
assert mode in ['positive','negative','missing_heading','long_prefix','encrypted']
escape=lambda t:t.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
stream=DecodedStreamObject();stream.set_data(('BT /F1 9 Tf 1 0 0 1 10 780 Tm 11 TL '+' '.join('('+escape(line)+') Tj T*'for line in lines)+' ET').encode('ascii'));page[NameObject('/Contents')]=writer._add_object(stream)
if mode=='encrypted':writer.encrypt('OWNED_PASSWORD')
with io.local(path).open('xb')as f:writer.write(f)
print('Owned PDF fixture created; no source or images.')
