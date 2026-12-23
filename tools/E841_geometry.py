from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfReader
from tools.E841_contract import pixels,aggregate
def geometry(source):
 reader=PdfReader(source,strict=True)
 if reader.is_encrypted or len(reader.pages)!=37:raise ValueError('known37pagecontainer')
 rows=[]
 for i in [24,25,26,27,28,29]:
  page=reader.pages[i];w=float(page.mediabox.width);h=float(page.mediabox.height);r=page.get('/Rotate',0);u=page.get('/UserUnit',1)
  if type(r).__name__=='NumberObject':r=int(r)
  if type(u).__name__ in ['NumberObject','FloatObject']:u=float(u)
  rows.append(dict(PDF_page=i+1,width=w,height=h,rotation=r,unit=u,pixels=pixels(w,h,r,u)))
 return dict(page_count=37,pages=rows,aggregate_RGB_bytes=aggregate(rows),DPI=144,fixed_PDF_pages=[25,26,27,28,29,30],no_text_extraction=True)
if __name__=='__main__':
 source=(R/sys.argv[1]).resolve();dest=(R/sys.argv[2]).resolve();assert source.is_relative_to(R) and dest.is_relative_to(R)
 with dest.open('x',encoding='utf8') as f:json.dump(geometry(source),f,indent=2);f.write('\n')
