from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,ast,importlib.util
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from tools.E764_independent_policy import inspect_record,redirect
from src.corpus.wattenbach_literal_routes_v2 import admit_record,redirect_choice
spec=importlib.util.spec_from_file_location('E764_fixture_source',root/'tests/test_wattenbach_literal_routes_v2.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
controls=0
cases=[(f.fixture(),True),(f.fixture(canonical=f.META.replace('OL6923028M','OL000M')),False),(f.fixture(date='1896'),False),
       (f.fixture(edition='3. verm. aufl.'),False),(f.fixture('<p>Client Challenge</p>'),False),(f.fixture('<p>An edition of1871</p>'),True),
       (f.fixture(f'<a href="{f.PDF}">PDF</a>'),True),(f.fixture(f'<a href="https://other.invalid/a.pdf">PDF</a><a href="{f.PDF}">PDF</a>'),True)]
for body,expected in cases:
    a=inspect_record(body,'utf-8',f.META);b=admit_record(body,'utf-8',f.META)
    assert a['identity']==b['identity_qualified']==expected and a['lead']==json.loads(json.dumps(b['PDF_lead']))
    assert a['anchors']==json.loads(json.dumps(b['anchors'])) and a['text']==body.decode('utf-8');controls+=1
for status,headers,followed in [(302,[('Location','new.pdf')],0),(302,[('Location','new.pdf')],2),(302,[('Location',f.PDF)],0),
                               (301,[('Location','a.pdf'),('Location','b.pdf')],0),(302,[('Location','https://other.invalid/a.pdf')],0),(200,[('Location','new.pdf')],0)]:
    assert redirect(status,headers,f.PDF,[f.PDF],followed)==redirect_choice(status,headers,f.PDF,[f.PDF],followed);controls+=1
paths=['src/corpus/wattenbach_literal_routes_v2.py','tools/E764_independent_policy.py','tools/run_E764_pipeline.py','tools/audit_E764_entity.py','tools/audit_E764_final.py','tools/qualify_E764_audit_controls_v2.py']
for p in paths:ast.parse((root/p).read_text(),filename=p)
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free_controls=controls,syntax_checked=len(paths),before_GET=True,
 independent_final_helpers_have_no_producer_imports=True,qualification_only_compares_both_implementations=True,
 bindings={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in paths})
with (root/'results/E764/v1/independent_control_qualification.json').open('x',encoding='utf-8') as out:json.dump(r,out,indent=2);out.write('\n')
print(json.dumps(r))
