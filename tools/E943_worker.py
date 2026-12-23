from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E943_io as io
from pypdf.errors import PdfReadError
role,source,out=sys.argv[1:];assert role in ['A','B']and io.local(out).is_relative_to(R/io.BASE)and(source==io.read(io.REG)['source_path']or io.local(source).is_relative_to(R/(io.BASE+'/qualification')))
io.local(out).mkdir(exist_ok=False);io.local(out+'/text').mkdir();before=io.sha(source);texts=[];rows=[];result=None;status='SOURCE_CONTRACT_REFUSAL';error=None;count=None
ParserError=PdfReadError
try:
 if role=='A':
  from pypdf import PdfReader
  reader=PdfReader(io.local(source),strict=True)
  if reader.is_encrypted:raise ValueError('encrypted')
  count=len(reader.pages)
  if count!=5:raise ValueError('count')
  for i in range(5):texts.append(reader.pages[i].extract_text())
  from tools.E943_outline_A import project
 else:
  import pypdfium2
  ParserError=pypdfium2.PdfiumError
  with pypdfium2.PdfDocument(str(io.local(source)))as reader:
   count=len(reader)
   if count!=5:raise ValueError('count')
   for i in range(5):
    page=reader[i]
    try:
     textpage=page.get_textpage()
     try:texts.append(textpage.get_text_bounded(errors='strict'))
     finally:textpage.close()
    finally:page.close()
  from tools.E943_outline_B import project
 for i,text in enumerate(texts,1):
  if type(text)is not str or len(text)>20000:raise ValueError('textcap')
  p=out+'/text/p'+str(i)+'.txt';io.local(p).open('xb').write(text.encode('utf8','strict'));rows.append(dict(PDF_page=i,path=p,sha256=io.sha(p),scalars=len(text)))
 result=project(texts);status='COMPLETE'
except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError,PdfReadError,ParserError)as e:error=type(e).__name__
assert io.sha(source)==before
io.write(out+'/result.json',dict(utc=io.now(),role=role,pid=os.getpid(),parent_pid=os.getppid(),source_SHA256=before,page_count=count,status=status,result=result,error_type=error,retained_page_texts=rows,no_image_render_or_pixel_request=True))
