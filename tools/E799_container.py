"""Strict container/first-eight geometry only; never extracts text."""
from pathlib import Path
import sys,json,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfReader
from tools.E784_contract import expected_pixels
def inspect(source):
    reader=PdfReader(source,strict=True)
    if reader.is_encrypted:raise ValueError('encrypted')
    count=len(reader.pages)
    if count<8:raise ValueError('fewer than eight pages')
    rows=[]
    for i in range(8):
        p=reader.pages[i];w=float(p.mediabox.width);h=float(p.mediabox.height);rot=p.get('/Rotate',0);unit=p.get('/UserUnit',1)
        if type(rot).__name__=='NumberObject':rot=int(rot)
        if type(unit).__name__ in ['NumberObject','FloatObject']:unit=float(unit)
        dims=expected_pixels(w,h,rot,unit)
        rows.append(dict(PDF_page=i+1,width=w,height=h,rotation=rot,unit=unit,pixels=dims))
    rgb=sum(r['pixels'][0]*r['pixels'][1]*3 for r in rows)
    if rgb>100663296:raise ValueError('aggregate RGB bound')
    return dict(page_count=count,unencrypted=True,pages=rows,aggregate_RGB_bytes=rgb,no_text_extraction=True)
if __name__=='__main__':
    source=(R/sys.argv[1]).resolve();output=(R/sys.argv[2]).resolve();assert source.is_relative_to(R) and output.is_relative_to(R)
    value=inspect(source)
    with output.open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(dict(pid=os.getpid(),page_count=value['page_count'],first_pages=8)))
