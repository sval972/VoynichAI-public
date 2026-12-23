from pathlib import Path
import sys,json,hashlib
from pypdf import PdfReader
import pypdf
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_reference import dimensions
q=json.loads((R/'results/E777/v1/runtime_qualification.json').read_text());fixture=R/q['fixture_path'];assert hashlib.sha256(fixture.read_bytes()).hexdigest()==q['fixture_sha256']
reader=PdfReader(fixture,strict=True);assert not reader.is_encrypted and len(reader.pages)==3
rows=[]
for n,p in enumerate(reader.pages,1):
    expected=dimensions(float(p.mediabox.width),float(p.mediabox.height),int(p.get('/Rotate',0)),float(p.get('/UserUnit',1)));assert expected==[900,600]
    rows.append(dict(page=n,expected=expected))
v=dict(status='PASS',source_free=True,no_historical_source_read=True,fixture=q['fixture_path'],fixture_sha256=q['fixture_sha256'],version=pypdf.__version__,page_checks=rows,new_PDF_authored=False)
with (R/'results/E786/v1/runtime_qualification.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('PASS:3installed pypdf geometry calls on preserved synthetic fixture')
