"""Actual installed APIs tested on source-free generated pages only."""
from pathlib import Path
import sys,json,hashlib,inspect,importlib.metadata
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E777_literal_policy import extract_selected,extract_plumber_selected
import pypdf,pdfplumber
from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
out=R/'results/E777/v1';fixture=out/'synthetic_three_pages.pdf'
w=pypdf.PdfWriter();markers=['TRAP_A','TRAP_B','TRAP_C']
for i,marker in enumerate(markers):
    p=w.add_blank_page(width=300,height=200)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    p[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})})
    stream=DecodedStreamObject();stream.set_data(f'BT /F1 12 Tf 30 100 Td ({marker} PAGE {i+1}) Tj ET'.encode('ascii'))
    p[NameObject('/Contents')]=w._add_object(stream)
with fixture.open('xb') as f:w.write(f)
rows=[]
for tool in ['pypdf','pdfplumber']:
    for page in [1,2,3]:
        text=extract_selected(pypdf.PdfReader(fixture,strict=True),page,3) if tool=='pypdf' else extract_plumber_selected(pdfplumber.open,fixture,page,3)
        assert markers[page-1] in text and all(m not in text for j,m in enumerate(markers) if j!=page-1)
        rows.append(dict(tool=tool,page=page,text=text))
v=dict(status='PASS',source_free=True,synthetic_markers=markers,synthetic_page_checks=rows,fixture_path=fixture.relative_to(R).as_posix(),fixture_sha256=hashlib.sha256(fixture.read_bytes()).hexdigest(),versions={n:importlib.metadata.version(n) for n in ['pypdf','pdfplumber','pdfminer.six']},module_paths=dict(pypdf=pypdf.__file__,pdfplumber=pdfplumber.__file__),pdfplumber_open_signature=str(inspect.signature(pdfplumber.open)),base_inherited_paths_removed=True,synthetic_only_not_historical_OCR_accuracy=True)
with (out/'runtime_qualification.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(dict(status='PASS',synthetic_checks=6,versions=v['versions'])))
