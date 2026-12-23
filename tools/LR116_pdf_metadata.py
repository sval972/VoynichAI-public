"""Bundled-runtime parser: metadata and page geometry only, no extraction."""
from pathlib import Path
import json,hashlib
from pypdf import PdfReader
root=Path(__file__).resolve().parents[1]
source=root/'data/raw/external_methods/LR116/source_entity.bin'
r=PdfReader(source,strict=True)
print(json.dumps(dict(pages=len(r.pages),metadata={str(k):str(v) for k,v in (r.metadata or {}).items()},
                     source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                     initial_pages=[dict(pdf_page=i+1,mediabox=list(map(float,r.pages[i].mediabox))) for i in range(min(2,len(r.pages)))],
                     content_extracted=False)))
