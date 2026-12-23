from pathlib import Path
from datetime import datetime,timezone
import sys,json,subprocess,os,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E785_locator import locate,select_candidates,walk_pages
from tools.E785_reference import reference_locate,reference_candidates
from tools.run_E785 import write,BUNDLED
(R/'results/E785/v1').mkdir(parents=True,exist_ok=False)
spec=[('ARS NOTARIA',[0]),(' ars\tNOTARIA. ',[0]),('Ars notaria.\r\nbody',[0]),('prefix\nARS NOTARIA\nbody',[1]),('V. ROSE, ars notaria.',[]),('ARSNOTARIA',[]),('ARS\nNOTARIA',[]),('ARS NOTARIA..',[]),('ARS NOTARIA extra',[]),('xARS NOTARIA',[]),('ARS NOTARİA',[]),('ARſ NOTARIA',[]),('ARS\u00a0NOTARIA',[]),('ARS NOTARIA\u2028',[]),('',[]),(' \t\r\n'*20+'ARS NOTARIA',[20]),(('x\n'*11)+'ARS NOTARIA',[11]),(('x\n'*12)+'ARS NOTARIA',[]),('ARS NOTARIA\nARS NOTARIA.',[0,1]),('a\rb\rARS NOTARIA',[2]),('📖\nARS NOTARIA',[1]),('\tARS  NOTARIA.\t',[0])]
fixtures=[]
for text,indices in spec:
    p=locate(text);r=reference_locate(text);assert p==r and [x['line_index'] for x in p]==indices,(text,p,r,indices)
    for hit in p:
        assert text[hit['start']:hit['end']]==hit['literal'] and len(hit['context'])<=12 and 1<=hit['nonblank_rank']<=12
    if text=='📖\nARS NOTARIA':assert p[0]['start']==2
    fixtures.append(dict(text=text,expected_line_indices=indices,producer=p,independent=r))
scenarios=[([dict(PDF_page=n,matches=[{}]) for n in [1,10,11,11,12,14,15]],[11,12,14]),([dict(PDF_page=20,matches=[]),dict(PDF_page=21,matches=[{}])],[21]),([],[])]
selection=[]
for rows,expected in scenarios:
    assert select_candidates(rows)==reference_candidates(rows)==expected;selection.append(dict(rows=rows,expected=expected))
for rows in [[dict(PDF_page=True,matches=[])],[dict(PDF_page=517,matches=[])],[dict(PDF_page=20,matches=[]),dict(PDF_page=19,matches=[])]]:
    for fn in [select_candidates,reference_candidates]:
        try:fn(rows)
        except ValueError:pass
        else:raise AssertionError('bad page selection')
walks=[]
for stop in [None,1,2,3]:
    calls=[]
    def action(n):calls.append(n);return n!=stop
    expected=list(range(1,4 if stop is None else stop+1));assert walk_pages(3,action)==calls==expected;walks.append(dict(stop=stop,calls=calls))
calls=[]
def exception_action(n):
    calls.append(n)
    if n==2:raise RuntimeError('fixture extraction failure')
try:walk_pages(3,exception_action)
except RuntimeError:pass
else:raise AssertionError('swallowed extraction error')
assert calls==[1,2]
for count in [0,-1,True,1.0,'3']:
    try:walk_pages(count,lambda n:(_ for _ in ()).throw(AssertionError('badcount callback')))
    except ValueError:pass
    else:raise AssertionError('bad count')
write('results/E785/v1/exclusive_fixture.json',{'source_free':True})
for path,error in [('results/E785/v1/exclusive_fixture.json',FileExistsError),('../outside_E785.json',ValueError)]:
    try:write(path,{})
    except error:pass
    else:raise AssertionError('path')
paths=['tools/E785_locator.py','tools/E785_reference.py','tools/run_E785.py','tools/qualify_E785.py','tools/qualify_E785_runtime.py','tools/audit_E785.py','tools/freeze_E785.py']
for p in paths:ast.parse((R/p).read_text(),filename=p)
env={k:v for k,v in os.environ.items() if k not in ['PYTHONPATH','PYTHONHOME']}
p=subprocess.run([BUNDLED,'-X','utf8',str(R/'tools/qualify_E785_runtime.py')],cwd=R,env=env,capture_output=True,timeout=30)
for name,body in [('stdout',p.stdout),('stderr',p.stderr)]:
    with (R/f'results/E785/v1/runtime.{name}.bin').open('xb') as f:f.write(body)
assert p.returncode==0,p.stderr
write('results/E785/v1/qualification.json',dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',source_free=True,no_historical_text_extraction=True,locator_fixtures=fixtures,selection_cases=selection,invalid_selection_cases=3,ordered_walk_cases=walks,exception_walk_stopped_at=calls,invalid_count_cases=5,path_cases=2,AST_paths=paths,actual_installed_API_checks=3,shared_library_accuracy_limit=True))
print(json.dumps(dict(status='PASS',locator_cases=len(fixtures),selection_cases=len(selection),ordered_walk_cases=4,exception_stop=True,actual_API_checks=3)))
