from pathlib import Path
import sys,json
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
def inspect(source):
    r=PdfReader(source,strict=True)
    if r.is_encrypted:raise ValueError('encrypted')
    count=len(r.pages)
    if count<1:raise ValueError('no pages')
    return dict(page_count=count,unencrypted=True,no_text_or_page_reading=True)
if __name__=='__main__':
    source=(R/sys.argv[1]).resolve();dest=(R/sys.argv[2]).resolve();assert source.is_relative_to(R) and dest.is_relative_to(R)
    with dest.open('x',encoding='utf8') as f:json.dump(inspect(source),f,indent=2);f.write('\n')
