from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from pypdf import PdfReader
import pypdf
from tools.E777_literal_policy import extract_selected
from tools.E785_locator import walk_pages
q=json.loads((R/'results/E777/v1/runtime_qualification.json').read_text());fixture=R/q['fixture_path'];assert hashlib.sha256(fixture.read_bytes()).hexdigest()==q['fixture_sha256']
reader=PdfReader(fixture,strict=True);rows=[]
def action(n):
    text=extract_selected(reader,n,3);assert f'TRAP_{chr(64+n)} PAGE {n}'==text and all(f'TRAP_{chr(64+j)}' not in text for j in [1,2,3] if j!=n)
    rows.append(dict(PDF_page=n,text=text));return True
assert walk_pages(3,action)==[1,2,3]
out=dict(status='PASS',source_free=True,fixture=q['fixture_path'],fixture_sha256=q['fixture_sha256'],version=pypdf.__version__,actual_installed_API_checks=rows,new_PDF_authored=False,no_historical_source_read=True)
with (R/'results/E785/v1/runtime_qualification.json').open('x',encoding='utf8') as f:json.dump(out,f,indent=2);f.write('\n')
print('PASS:three installed pypdf page calls using preserved source-free fixture')
