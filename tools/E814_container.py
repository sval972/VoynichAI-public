from pathlib import Path
import sys,json
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
def inspect(source):
 reader=PdfReader(source,strict=True)
 if reader.is_encrypted:raise ValueError('encrypted')
 n=len(reader.pages)
 if not 1<=n<=200:raise ValueError('page-count bound')
 return dict(page_count=n,unencrypted=True,no_text_or_page_reading=True)
if __name__=='__main__':
 source=(R/sys.argv[1]).resolve();out=(R/sys.argv[2]).resolve();assert source.is_relative_to(R) and out.is_relative_to(R)
 value=inspect(source)
 with out.open('x',encoding='utf8') as f:json.dump(value,f,indent=2);f.write('\n')
