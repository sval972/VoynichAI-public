"""Preserved pypdf fallback, location guidance only, no verified historical entry."""
from pathlib import Path
from hashlib import sha256
import re,json,time,platform
import pypdf
from pypdf import PdfReader
D=Path('literature/raw/LR025');source=D/'b31362679_1940_edition.pdf';target=D/'edition_locator_extraction_v2.txt';record=D/'11_extraction_manifest_v2.json'
assert not target.exists() and not record.exists();T=time.perf_counter()
reader=PdfReader(source);pages=[];hits=[]
for page,obj in enumerate(reader.pages,1):
    content=obj.extract_text() or '';pages.append(content);lines=content.splitlines()
    for index,line in enumerate(lines):
        if re.search(r'junip|gen[eéè]v|\barar\b|عرعر',line,re.I):
            hits.append(dict(pdf_page=page,line=index+1,locator_context='\n'.join(lines[max(0,index-2):index+3]),not_verified_reading=True))
text='\f'.join(pages);target.write_text(text,encoding='utf-8')
info=dict(source_sha256=sha256(source.read_bytes()).hexdigest(),extraction_sha256=sha256(target.read_bytes()).hexdigest(),source_unchanged=True,pdf_pages=len(reader.pages),characters=len(text),replacement_characters=text.count('\ufffd'),locator_hits=hits,method='pypdf PdfReader page.extract_text without source normalization',python=platform.python_version(),pypdf=pypdf.__version__,seconds=time.perf_counter()-T,OCR_or_extraction_only_no_verified_entry=True,failed_optional_backend_preserved='10_extraction_failure_v1.json')
record.write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(pdf_pages=len(pages),characters=len(text),hit_count=len(hits),first_hits=hits[:25],seconds=info['seconds']),ensure_ascii=False))
