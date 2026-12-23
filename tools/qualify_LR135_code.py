from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,ast,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR135_link_policy import purposes,first_links,validate
from tools.audit_LR135_final import reference_purposes,reference_first
sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
reg=json.loads((R/'data/metadata/LR135_preregistration.json').read_text())
for p,h in reg['bindings'].items():assert sha(p)==h,p
fixtures=[]
for label,expected in [('Search APIs',['search']),('Search documentation',['search']),('Metadata Read API',['metadata']),('Metadata API',['metadata']),('Metadata Write API',[]),('Metadata Modify API',[]),('Search and Metadata APIs',['search']),('Other link',[])]:
    a=purposes(label);b=reference_purposes(label);assert a==b==expected;fixtures.append(dict(label=label,expected=expected,producer=a,independent=b))
args=lambda n:dict(click=[dict(ref_id='FAKE_PORTAL',id=n)],response_length='long')
links=[dict(label='Other link',documentation_link=False,args=args(0)),dict(label='Search APIs',documentation_link=True,args=args(1)),dict(label='Search documentation',documentation_link=True,args=args(2)),dict(label='Metadata Read API',documentation_link=True,args=args(3)),dict(label='Metadata API',documentation_link=True,args=args(3))]
assert first_links(links)==reference_first(links)==[1,3]
initial=reg['initial_arguments'];calls=[dict(kind='portal',args=initial),dict(kind='child',link_index=1,args=args(1)),dict(kind='child',link_index=3,args=args(3))];assert validate(calls,links,True,initial)
bad=[(calls,False),(calls[1:],True),(calls+[calls[-1]],True),(calls[:2],True),(calls[:1]+[dict(kind='child',link_index=1,args=args(2)),calls[-1]],True)]
for plan,ready in bad:
    try:validate(plan,links,ready,initial)
    except ValueError:pass
    else:raise AssertionError('Bad portal/navigation plan accepted')
paths=['tools/LR135_link_policy.py','tools/audit_LR135_final.py','tools/qualify_LR135_code.py','tools/freeze_LR135_code.py','tools/prepare_LR135_portal.py','tools/freeze_LR135_evidence.py']
for p in paths:ast.parse((R/p).read_text(),filename=p)
out=R/'results/LR135/v1';out.mkdir(parents=True,exist_ok=False)
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',before_portal_open=True,label_fixtures=fixtures,link_selection=dict(links=links,expected=[1,3]),invalid_plans=5,bindings={p:sha(p) for p in paths})
with (out/'qualification.json').open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
print('LR1358literal-label/first-dedup/5invalidplan controlsPASS')
