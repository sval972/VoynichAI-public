from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
from pypdf import PdfReader
from pypdf.errors import PdfReadError
source,dest=sys.argv[1:];assert io.local(dest).is_relative_to(R/(io.BASE))
try:
 reader=PdfReader(io.local(source),strict=True);n=len(reader.pages)
 if reader.is_encrypted or not 4<=n<=64:raise ValueError('count/encryption')
 rows=[]
 for i in range(4):
  page=reader.pages[i];rot=int(page.get('/Rotate',0));unit=float(page.get('/UserUnit',1))
  rows.append(dict(PDF_page=i+1,MediaBox=[float(x)for x in page.mediabox],rotation=rot,UserUnit=unit))
 value=dict(page_count=n,pages=rows,no_text_extraction=True);ready=True;error=None
except(ValueError,PdfReadError,UnicodeError,TypeError,OverflowError)as err:value=None;ready=False;error=type(err).__name__
io.write(dest,dict(utc=io.now(),source_SHA256=io.sha(source),ready=ready,value=value,error_type=error))
