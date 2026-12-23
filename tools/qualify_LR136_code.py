from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,ast,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR136_link_policy import role,selected_link,validate
from tools.audit_LR136_final import reference_role,reference_link
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
reg=json.loads((R/'data/metadata/LR136_preregistration.json').read_text())
for p,h in reg['bindings'].items():assert sha(p)==h,p
fixtures=[]
for label,expected in [('Search APIs','search_doc'),('Advanced Search','search_doc'),('Scraping API','search_doc'),('RESTful microservices','microservice_overview'),('Internet Archive RESTful microservices','microservice_overview'),('Metadata API',None),('Search Box',None),('Query syntax','syntax_doc'),('Parameters','syntax_doc'),('Other link',None)]:
    a=role(label);b=reference_role(label);assert a==b==expected;fixtures.append(dict(label=label,expected=expected,producer=a,independent=b))
args=lambda n:dict(click=[dict(ref_id='FAKE_DOC',id=n)],response_length='long')
links=[dict(label='RESTful microservices',documentation_link=True,data_request=False,args=args(0)),dict(label='Search APIs',documentation_link=True,data_request=True,args=args(1)),dict(label='Search API documentation',documentation_link=True,data_request=False,args=args(2)),dict(label='Query syntax',documentation_link=True,data_request=False,args=args(3))]
parent=dict(identity_admitted=True,query_syntax_complete=False,links=links);branches=[]
for p,stage,expected in [(parent,1,2),(dict(parent,links=links[:2]),1,0),(parent,2,2),(dict(parent,identity_admitted=False),1,None),(dict(parent,query_syntax_complete=True),1,None),(dict(parent,links=[links[-1]]),2,0)]:
    assert selected_link(p,stage)==reference_link(p,stage)==expected;branches.append(dict(parent=p,stage=stage,expected=expected))
child=dict(kind='documentation_child',parent_call_index=0,link_index=2,args=args(2),identity_admitted=True,query_syntax_complete=True,links=[])
index=dict(kind='index',args=reg['initial_arguments'],**parent);valid=[index,child];assert validate(valid,reg['initial_arguments'])
bad=[valid[1:],valid+[child,child],[dict(index,identity_admitted=False),child],[index,dict(child,link_index=0)],[index,dict(child,args=args(3))],[index,dict(child,parent_call_index=1)]]
for p in bad:
    try:validate(p,reg['initial_arguments'])
    except ValueError:pass
    else:raise AssertionError('Bad doc navigation accepted')
paths=['tools/LR136_link_policy.py','tools/audit_LR136_final.py','tools/qualify_LR136_code.py','tools/freeze_LR136_code.py','tools/prepare_LR136_index.py','tools/freeze_LR136_evidence.py']
for p in paths:ast.parse((R/p).read_text(),filename=p)
out=R/'results/LR136/v1';out.mkdir(parents=True,exist_ok=False)
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_navigation=True,label_fixtures=fixtures,branch_fixtures=branches,invalid_plans=6,bindings={p:sha(p) for p in paths})
with (out/'qualification.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('LR13610labels/6branch/6invalidplan sourcefreecontrolsPASS')
