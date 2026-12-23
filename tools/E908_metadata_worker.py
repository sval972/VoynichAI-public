from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E908_io as io
mode,source,out=sys.argv[1:];assert mode in ['pypdf','XML_ET','XML_DOM']
if mode=='pypdf':
 from pypdf.errors import PdfReadError
 refused=(ValueError,UnicodeError,PdfReadError)
else:
 from xml.etree.ElementTree import ParseError
 from xml.parsers.expat import ExpatError
 refused=(ValueError,UnicodeError,ParseError,ExpatError)
try:
 if mode=='pypdf':
  from pypdf import PdfReader
  from tools.E908_contract import geometry
  reader=PdfReader(io.local(source),strict=True)
  if reader.is_encrypted or not 1<=len(reader.pages)<=2048:raise ValueError('container')
  rows=[]
  for i,page in enumerate(reader.pages,1):
   rot=page.get('/Rotate',0);unit=page.get('/UserUnit',1)
   if type(rot).__name__=='NumberObject':rot=int(rot)
   if type(unit).__name__ in ['NumberObject','FloatObject']:unit=float(unit)
   crop_present=page.get('/CropBox')is not None
   rows.append(dict(PDF_page=i,MediaBox=[float(x) for x in page.mediabox],CropBox=[float(x) for x in page.cropbox],rotation=rot,UserUnit=unit,CropBox_present_in_processed_page_dictionary=crop_present))
  value=dict(page_count=len(rows),pages=rows,no_page_text_or_pixels=True);geometry(value)
 else:
  if mode=='XML_ET':from tools.E908_contract import xml_metadata
  else:from tools.E908_reference import xml_metadata
  value=xml_metadata(io.local(source).read_bytes())
 result=dict(ready=True,value=value,diagnostic=None)
except refused as error:
 # A completed source parser refusal is retained, never replaced with another parameter/schema.
 result=dict(ready=False,value=None,diagnostic=dict(type=type(error).__name__,message=str(error)))
io.write(out,dict(utc=io.now(),mode=mode,source_sha256=io.sha(source),**result));print(json.dumps(dict(mode=mode,ready=result['ready'])))
