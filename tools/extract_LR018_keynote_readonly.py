from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from pypdf import PdfReader
from tools.run_positional_inventory import dump,sha
D=Path('literature/raw/LR018');p=D/'Davis_2022_keynote2_original.pdf';r=PdfReader(p);out=D/'keynote2_text_pypdf_v1.txt';assert not out.exists();pages=[page.extract_text() for page in r.pages];out.write_text('\n\f\n'.join(pages),encoding='utf-8');dump(D/'text_extraction_manifest.json',dict(source_sha256=sha(p),pages=len(pages),text_sha256=sha(out),page_characters=[len(p) for p in pages],metadata={str(k):str(v) for k,v in r.metadata.items()},extractor='pypdf',source_unchanged=True,prior_poppler_pdftotext_missing_no_text_output_created=True));print(dict(pages=len(pages),characters=sum(map(len,pages))))
