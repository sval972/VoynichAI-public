from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfReader
from tools.E847_contract import schedule,pixels,aggregate
from tools import E847_io as io
def geometry(source,pages,dpi):
 schedule(pages,dpi);pdf=PdfReader(source,strict=True)
 if pdf.is_encrypted or len(pdf.pages)!=21:raise ValueError('known container')
 rows=[]
 for n in pages:
  p=pdf.pages[n-1];w=float(p.mediabox.width);h=float(p.mediabox.height);r=p.get('/Rotate',0);u=p.get('/UserUnit',1)
  if type(r).__name__=='NumberObject':r=int(r)
  if type(u).__name__ in ['NumberObject','FloatObject']:u=float(u)
  rows.append(dict(PDF_page=n,width=w,height=h,rotation=r,unit=u,pixels=pixels(w,h,r,u)))
 return dict(page_count=21,pages=rows,aggregate_RGB_bytes=aggregate(rows),DPI=dpi,fixed_PDF_pages=pages,no_text_extraction=True)
if __name__=='__main__':
 rp,out=sys.argv[1:];reg=io.read(rp);io.write(out,geometry(io.local(reg['source_path']),reg['fixed_PDF_pages'],reg['DPI']));print('geometry complete')
