from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E808_contract import pixels,aggregate
from pypdf import PdfReader
def geometry(source):
    r=PdfReader(source,strict=True)
    if r.is_encrypted or len(r.pages)!=49:raise ValueError('container not ready')
    rows=[]
    for i in [20,21,22,23,24,25,26,27,28,29,30,31]:
        p=r.pages[i];width=float(p.mediabox.width);height=float(p.mediabox.height);rotation=p.get('/Rotate',0);unit=p.get('/UserUnit',1)
        if type(rotation).__name__=='NumberObject':rotation=int(rotation)
        if type(unit).__name__ in ['NumberObject','FloatObject']:unit=float(unit)
        rows.append(dict(PDF_page=i+1,width=width,height=height,rotation=rotation,unit=unit,pixels=pixels(width,height,rotation,unit)))
    return dict(page_count=len(r.pages),pages=rows,aggregate_RGB_bytes=aggregate(rows),DPI=216,fixed_PDF_pages=[21,22,23,24,25,26,27,28,29,30,31,32],no_text_extraction=True)
if __name__=='__main__':
    source=(R/sys.argv[1]).resolve();dest=(R/sys.argv[2]).resolve();assert source.is_relative_to(R) and dest.is_relative_to(R)
    result=geometry(source)
    with dest.open('x',encoding='utf8') as f:json.dump(result,f,indent=2);f.write('\n')
