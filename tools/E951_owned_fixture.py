"""Owned synthetic PDFs for the complete identity/outline workflow only."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
from pypdf import PdfWriter
from pypdf.generic import NameObject,DictionaryObject,DecodedStreamObject
mode,path=sys.argv[1:];assert io.local(path).is_relative_to(R/(io.BASE+'/qualification'));r=io.read(io.REG)
assert mode in ['positive','negative','missing_name','missing_heading','long_prefix','encrypted','no_outline','one_page','seven_pages','zero_pages']
writer=PdfWriter();pages=0 if mode=='zero_pages'else 1 if mode=='one_page'else 7 if mode=='seven_pages'else 6
font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
for index in range(pages):
 page=writer.add_blank_page(width=600,height=1000)
 page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):writer._add_object(font)})})
 if index==0:
  lines=[r['target_title']]+r['target_author_literals']+['Owned synthetic abstract.','I. INTRODUCTION','OWNED FOLLOWING BODY']
  if mode=='negative':lines[0]='Different owned title'
  if mode=='missing_name':lines[1]='Different owned author'
  if mode=='missing_heading':lines.remove('I. INTRODUCTION')
  if mode=='long_prefix':lines=['X'*80]*60+lines
  if mode=='one_page':lines+=['II. DATABASE','Owned body not identity prefix.']
 elif index==1:lines=['II. METHODS'if mode=='no_outline'else'II. DATABASE','Owned section body.']
 else:lines=['Owned additional page '+str(index+1)]
 escape=lambda t:t.replace('\\','\\\\').replace('(','\\(').replace(')','\\)')
 stream=DecodedStreamObject();stream.set_data(('BT /F1 8 Tf 1 0 0 1 10 980 Tm 11 TL '+' '.join('('+escape(line)+') Tj T*'for line in lines)+' ET').encode('ascii'));page[NameObject('/Contents')]=writer._add_object(stream)
if mode=='encrypted':writer.encrypt('OWNED_PASSWORD')
with io.local(path).open('xb')as f:writer.write(f)
print('Owned composite PDF fixture created, no source or images.')
