from pathlib import Path
import sys,copy,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1088_io as io
from tools.E1088_driver import run,validate
from tools.E1088_lifecycle import semantic_check
root=io.BASE+'/qualification/controls';io.owned(root).mkdir(exist_ok=False);owned=io.read('data/metadata/E1088_owned_fixtures.json');fixtures=owned['fixtures'];oracle=owned['hand_oracles'];checks=0;counter=0
def check(x):
    global checks
    assert x;checks+=1
def flow(name,faults=None):
    global counter
    v=fixtures[name];folder=root+'/'+str(counter);counter+=1;io.owned(folder).mkdir();source=folder+'/owned.pdf';io.owned(source).open('xb').write(io.owned(v['path']).read_bytes());c=dict(source=source,source_bytes=v['bytes'],source_SHA256=v['SHA256'],owned_page_count=v['count'],faults=faults or{});config=folder+'/config.json';io.write(config,c);return run(config,folder+'/run',True)
io.write(root+'/whole_hand_page2_text_oracles.json',oracle);positive=None
for name in fixtures:
    a=flow(name);check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'])
    if name in ['two','three']:
        check(a['usable']and a['page_count']==fixtures[name]['count'])
        for w in a['witnesses']:check(w['text']==oracle[w['reader']]and 'UNSELECTED'not in w['text']and w['physical_PDF_page']==2)
        if name=='two':positive=a
    else:check(not a['usable']and a['witnesses']is None)
faults=['failure','missing','deadline','ledger_missing','ledger_mutation','ledger_truncation','input_mutation','wrong_page','wrong_count','non_text','empty']
for role in ['A','B']:
    for fault in faults:
        a=flow('two',{role:fault});check(a['P0']!='PASS_SCOPED_PROVENANCE'and not a['usable']and a['all_owned_children_ended'])
for role in ['A','B']:
    for fault in ['wrong_runtime_context','runtime_hash_mutation','runtime_dependency_missing']:
        a=flow('two',{role:fault});check(a['P0']=='PASS_SCOPED_PROVENANCE'and not a['usable']and a['all_owned_children_ended']);result=io.read(next(v['result']for v in a['actors']if v['role']==role));check(result['runtime_gate_pass']is False and type(result['reader_callback_entries'])is int and result['reader_callback_entries']==0 and result['projection']is None)
a=flow('two',{'A':'oversize_text','B':'oversize_text'});check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='WHOLE_WINDOW_CAP_REFUSAL'and not a['usable']and a['witnesses']is None)
for text,want in [('OWNED',True),(' Ω\n',True),('',False),(' \t\n',False),(None,False),(True,False),('\ud800',False)]:
    try:got=io.valid_text(text)
    except Exception:got=False
    check(got is want)
v=positive['witnesses'][0];plain={k:v[k]for k in ['page_count','physical_PDF_page','text','engine','engine_version','profile']}
for k,value in [('page_count',True),('physical_PDF_page',True),('physical_PDF_page',1),('engine','MuPDF'),('text',None),('engine_version',1),('profile',None)]:
    z=dict(plain);z[k]=value
    try:validate(z,'A',2);accepted=True
    except Exception:accepted=False
    check(not accepted)
entry=dict(entry_anchor='OWNED UNITS .... 7',heading_anchor='OWNED UNITS',printed_page_label='7',topic='UNITS');m=dict(primary=True,entries={'A':entry,'B':copy.deepcopy(entry)},compatible_entries=True,explanation='OWNED navigation entry linkage only.',semantic_observers=1,identity_assessment='UNASSESSED_NOT_RECOVERED',printed_page_to_physical_offset_inferred=False);check(semantic_check(positive,m)['status']=='PASS_LITERAL_NAVIGATION_LINKAGE_ONLY')
for key,value in [('primary',1),('semantic_observers',True),('compatible_entries',False),('identity_assessment','VERIFIED'),('printed_page_to_physical_offset_inferred',True)]:
    bad=copy.deepcopy(m);bad[key]=value
    try:semantic_check(positive,bad);accepted=True
    except Exception:accepted=False
    check(not accepted)
for key,value in [('entry_anchor','GUESSED'),('heading_anchor','MISSING'),('printed_page_label','999'),('topic','IDENTITY')]:
    bad=copy.deepcopy(m);bad['entries']['A'][key]=value
    try:semantic_check(positive,bad);accepted=True
    except Exception:accepted=False
    check(not accepted)
bad=copy.deepcopy(m);bad['primary']=False;bad['entries']={'A':None,'B':None};bad['compatible_entries']=None;check(semantic_check(positive,bad)['primary']is False)
# The exact production binding verifier must reject an altered expected map.
pins=io.read(io.OWNED_MANIFEST)['bindings'];one=next(iter(pins));bad={one:'0'*64}
try:io.verify_map(bad);accepted=True
except Exception:accepted=False
check(not accepted);check(io.verify(io.OWNED_MANIFEST))
raw=io.render(positive);payload=len(json.dumps(io.public(positive),ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('ascii'));s=io.read(io.SPEC);check(io.render(positive,dict(s,summary_payload_cap=payload,view_cap=len(raw)))==raw);check(io.render(positive,dict(s,summary_payload_cap=payload-1))is None);check(io.render(positive,dict(s,view_cap=len(raw)-1))is None)
for v,want in [(dict(exit_code=0,output=raw.decode('ascii')),True),(dict(exit_code=True,output=raw.decode('ascii')),False),(dict(exit_code=0,output=raw[:-1].decode('ascii')),False),(dict(exit_code=0,output=raw.decode('ascii'),session_id=1),False)]:
    try:got=io.exact_return(v,raw)
    except Exception:got=False
    check(got is want)
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1088*')if p.suffix=='.py']+[io.SPEC,io.OWNED_MANIFEST,'data/metadata/E1088_owned_fixtures.json',root+'/whole_hand_page2_text_oracles.json']
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
io.storage();io.write('data/metadata/E1088_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,owned_PDF_cases=len(fixtures),both_worker_faults=22,actual_context_runtime_negative_flows=6,negative_reader_entries=0,whole_overcap_refusal_flows=1,complete_engine_specific_hand_oracles=True,production_binding_and_runtime_verifier_always_exercised=True,actual_source_text_APIs=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1088 owned wholepage2/actual production gate/zero-reader negatives/process/typed ledger/cap/literal linkage/original return checks PASS; zero real source.')
