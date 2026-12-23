from pathlib import Path
import sys,copy,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1086_io as io
from tools.E1086_driver import run,validate
from tools.E1086_lifecycle import semantic_check
root=io.BASE+'/qualification/controls';io.local(root).mkdir(exist_ok=False);fixtures=io.read('data/metadata/E1086_owned_fixtures.json')['fixtures'];checks=0
def check(x):
    global checks
    assert x;checks+=1
def flow(name,i,fault=None):
    v=fixtures[name];folder=root+'/'+str(i);io.local(folder).mkdir();source=folder+'/owned.pdf';io.local(source).open('xb').write(io.local(v['path']).read_bytes());c=dict(source=source,source_bytes=v['bytes'],source_SHA256=v['SHA256'],owned_page_count=v['count'])
    if fault:role,f=fault.split(':');c['faults']={role:f}
    config=folder+'/config.json';io.write(config,c);return run(config,folder+'/run',True)
oracle={'A':'OWNED TITLE\nOWNED SECOND','B':'OWNED TITLE\nOWNED SECOND\n'};io.write(root+'/whole_hand_text_oracles.json',oracle)
counter=0;positive=None
for name in fixtures:
    a=flow(name,counter);counter+=1;check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'])
    if name in ['one','multi']:
        check(a['usable']and a['page_count']==fixtures[name]['count'])
        for w in a['witnesses']:check(w['text']==oracle[w['reader']]and 'UNSELECTED PAGE SENTINEL'not in w['text'])
        if name=='one':positive=a
    else:check(a['usable']is False and a['witnesses']is None)
faults=[r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','wrong_page','wrong_count','non_text','empty']]
for fault in faults:
    a=flow('one',counter,fault);counter+=1;check(a['P0']!='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and not a['usable'])
for text,want in [('OWNED',True),(' Ω\n',True),('',False),(' \t\n',False),(None,False),(1,False),('\ud800',False)]:
    try:got=io.valid_text(text)
    except Exception:got=False
    check(got is want)
v=positive['witnesses'][0];plain={k:v[k]for k in ['page_count','physical_PDF_page','text','engine','engine_version','profile']}
for k,value in [('page_count',True),('physical_PDF_page',True),('physical_PDF_page',2),('engine','MuPDF'),('text',False),('engine_version',1),('profile',None)]:
    z=dict(plain);z[k]=value
    try:validate(z,'A',1);accepted=True
    except Exception:accepted=False
    check(not accepted)
m=dict(primary=True,title_anchors={'A':'OWNED TITLE','B':'OWNED TITLE'},organization_or_author_anchors={'A':None,'B':None},edition_or_date_anchors={'A':None,'B':None},explanation='OWNED literal title; no semantic claim about source.',semantic_observers=1,physical_identity='NOT_VERIFIED');check(semantic_check(positive,m)['status']=='PASS_LITERAL_FIELD_LINKAGE_ONLY')
for field,value in [('primary',1),('semantic_observers',True),('physical_identity','VERIFIED'),('title_anchors',{'A':'NOT IN SOURCE','B':'OWNED TITLE'}),('edition_or_date_anchors',{'A':'GUESSED DATE','B':None})]:
    z=copy.deepcopy(m);z[field]=value
    try:semantic_check(positive,z);accepted=True
    except Exception:accepted=False
    check(not accepted)
raw=io.render(positive);payload=len(json.dumps(io.public(positive),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii'));s=io.read(io.SPEC)
check(io.render(positive,dict(s,summary_payload_cap=payload,view_cap=len(raw)))==raw)
check(io.render(positive,dict(s,summary_payload_cap=payload-1))is None);check(io.render(positive,dict(s,view_cap=len(raw)-1))is None)
for v,want in [(dict(exit_code=0,output=raw.decode('ascii')),True),(dict(exit_code=True,output=raw.decode('ascii')),False),(dict(exit_code=0,output=raw[:-1].decode('ascii')),False),(dict(exit_code=0,output=raw.decode('ascii'),session_id=1),False)]:
    try:got=io.exact_return(v,raw)
    except Exception:got=False
    check(got is want)
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1086*')if p.suffix=='.py']+[io.SPEC,'data/metadata/E1086_owned_fixtures.json',root+'/whole_hand_text_oracles.json']
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
io.write('data/metadata/E1086_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,owned_PDF_cases=len(fixtures),both_worker_faults=len(faults),engine_specific_whole_hand_oracles=True,unselected_page_sentinel_excluded=True,new_source_text_extractions=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1086 owned complete raw first-page text/process/type/cap/semantic-linkage/receipt checks PASS; actual source text untouched.')
