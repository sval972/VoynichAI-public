from pathlib import Path
import sys,json,copy,subprocess,io as bytesio,http.client,unittest.mock as mock
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1074_io as io
from tools.E1074_driver import run
from tools.E1073_assessment import check as semantic
from tools import E1074_transport as tr
root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False);s=io.read(io.SPEC);checks=0
def check(v):
    global checks
    assert v;checks+=1
with io.local(root+'/factory_stdout.bin').open('xb')as out,io.local(root+'/factory_stderr.bin').open('xb')as err:
    p=subprocess.Popen([s['BUNDLED'],'-B','-X','utf8',str(R/'tools/E1074_owned_factory_v2.py')],cwd=R,env=io.env(),stdout=out,stderr=err,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0));code=p.wait(timeout=30)
io.write(root+'/factory_terminal.json',dict(parent_pid=__import__('os').getpid(),child_pid=p.pid,returncode=code,child_ended=p.poll()is not None));check(code==0)
cases=io.read(root+'/fixture_manifest.json')['cases'];supported=[]
for i,case in enumerate(cases):
    folder=root+'/case_'+str(i);io.local(folder).mkdir();config=folder+'/config.json';source=case['path'];io.write(config,dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));a=run(config,folder+'/run',True);check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']);check((a['status']=='TWO_ENGINE_SELECTED_TEXT_CONTRACT_PASS')is case['supported']);check(a['container_and_page_contracts_identical'])
    if case['supported']:
        check(a['common']==dict(page_count=case['page_count'],selected_physical_pages=case['selected']));check('OWNED_UNSELECTED_PAGE5_SENTINEL'not in json.dumps(a['text_witnesses']));check(io.render(a)is not None);supported.append((case,a))
        for role,w in a['text_witnesses'].items():
            check(len(w['pages'])==len(case['selected'])and w['unselected_pages_text_extracted']==0 and w['OCR_or_image_extraction_requested']is False)
            if case['name']in ['five','two']:
                for row in w['pages']:check('OWNED PAGE '+str(row['physical_PDF_page'])in row['text'])
good=supported[0][0]['path']
for i,fault in enumerate([r+':'+f for r in ['A','B']for f in ['failure','missing','deadline','disagreement','ledger_missing','ledger_mutation','ledger_truncation','input_mutation']]):
    folder=root+'/flow_'+str(i);io.local(folder).mkdir();source=folder+'/owned.pdf';io.local(source).open('xb').write(io.local(good).read_bytes());role,f=fault.split(':');config=folder+'/config.json';io.write(config,dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source),faults={role:f}));a=run(config,folder+'/run',True);check(a['all_owned_children_ended'])
    if f=='disagreement':check(a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='PDF_ENGINE_CONTRACT_DISAGREEMENT'and a['text_witnesses']is None)
    else:check(a['P0']!='PASS_SCOPED_PROVENANCE')
fake=copy.deepcopy(supported[0][1])
for role in ['A','B']:fake['text_witnesses'][role]['pages'][0]['text']='x'*40000
check(io.render(fake)is None)
fake_audit=dict(text_witnesses={role:dict(pages=[dict(physical_PDF_page=1,text='OWNED HOMUS between pen-down and pen-up actions on a tablet')])for role in ['A','B']})
flags=['HOMUS_identity','explicit_pen_down_up_stroke_definition','capture_device_documented'];blank=dict(flags={k:None for k in flags},primary=None,anchors={k:None for k in flags},explanation='OWNED unavailable',semantic_observers=1,source_status='DOCUMENTARY_ASSERTIONS_ONLY',physical_pen_contacts_proven=False,native_or_dataset_admitted=False,usable_selected_window=False);check(semantic(blank,fake_audit,False)['primary']is None)
positive=copy.deepcopy(blank);positive.update(flags=dict(HOMUS_identity=True,explicit_pen_down_up_stroke_definition=True,capture_device_documented=True),primary=True,usable_selected_window=True)
for key,text in [('HOMUS_identity','HOMUS'),('explicit_pen_down_up_stroke_definition','between pen-down and pen-up actions'),('capture_device_documented','tablet')]:positive['anchors'][key]={role:dict(physical_PDF_page=1,text=text)for role in ['A','B']}
check(semantic(positive,fake_audit,True)['primary']is True)
for kind in ['missing_anchor','wrong_page','physical_upgrade','data_upgrade','bool_observer','more_words','unknown_promoted','missing_engine']:
    v=copy.deepcopy(positive)
    if kind=='missing_anchor':v['anchors']['HOMUS_identity']['A']['text']='ABSENT'
    elif kind=='wrong_page':v['anchors']['HOMUS_identity']['B']['physical_PDF_page']=2
    elif kind=='physical_upgrade':v['physical_pen_contacts_proven']=True
    elif kind=='data_upgrade':v['native_or_dataset_admitted']=True
    elif kind=='bool_observer':v['semantic_observers']=True
    elif kind=='more_words':v['anchors']['HOMUS_identity']['A']['text']='OWNED '*26
    elif kind=='unknown_promoted':v['flags']['explicit_pen_down_up_stroke_definition']=None;v['anchors']['explicit_pen_down_up_stroke_definition']=None
    else:del v['anchors']['HOMUS_identity']['B']
    try:semantic(v,fake_audit,True);bad=False
    except Exception:bad=True
    check(bad)
class Sock:
    def __init__(self,data):self.f=bytesio.BytesIO(data)
    def makefile(self,*a,**k):return self.f
class Opener:
    def __init__(self,r):self.r=r;self.calls=0
    def open(self,req,timeout):self.calls+=1;check(req.full_url==s['url']and req.get_method()=='GET'and timeout==10);return self.r
def response(data=b'AB',headers=b'Content-Type: application/pdf\r\n'):
    r=http.client.HTTPResponse(Sock(b'HTTP/1.1 200 OK\r\n'+headers+b'\r\n'+data));r.begin();r.url=s['url'];return r
for i,headers in enumerate([b'',b'Content-Type: application/octet-stream\r\n',b'Content-Type: application/pdf; charset=utf-8\r\n',b'Content-Type: application/pdf\r\nContent-Length: 8388609\r\n',b'Content-Type: application/pdf\r\nTransfer-Encoding: chunked\r\nContent-Length: 2\r\n']):
    r=response(headers=headers);r.read1=lambda n:(_ for _ in ()).throw(AssertionError('Refused-header read'));op=Opener(r);dest=io.local(root+'/refusal_'+str(i)+'.bin');m=tr.acquire(s,dest,op,lambda:0);check(m['body_status']=='HEADER_OR_STATUS_REFUSAL'and m['explicit_read_calls']==0 and not dest.exists()and op.calls==1)
for i,(data,want)in enumerate([(b'12345678','COMPLETE'),(b'123456789','OVER_CAP')]):
    r=response(data);op=Opener(r);m=tr.acquire(dict(s,body_cap=8,chunk_size=3),io.local(root+'/transfer_'+str(i)+'.bin'),op,lambda:0);check(m['body_status']==want)
with mock.patch.object(Path,'open',side_effect=OSError('Owned disk preservation')):
    r=response();op=Opener(r)
    try:tr.acquire(s,io.local(root+'/diskfail.bin'),op,lambda:0);raised=False
    except OSError:raised=True
    check(raised and r.fp is None and r.closed)
whole=b'OWNED WHOLE ASCII\n'
for v,want in [(dict(exit_code=0,output=whole.decode()),True),(dict(exit_code=True,output=whole.decode()),False),(dict(exit_code=1,output=whole.decode()),False),(dict(exit_code=0,output=whole.decode()[:-1]),False),(dict(exit_code=0,output=whole.decode(),session_id=1),False)]:
    try:got=io.exact_return(v,whole)
    except Exception:got=False
    check(got is want)
from tools.E1074_preflight import qualify_capsules
qualify_capsules();runtime=io.runtime();check(any('pypdf'in r['path']for r in runtime)and any('E1056_pdf2'in r['path']for r in runtime))
paths=[p.relative_to(R).as_posix()for p in(R/'tools').glob('*E1074*')if p.is_file()and p.suffix=='.py']+['tools/E1056_io.py','tools/E1069_io.py','tools/E1064_selector_B.py','tools/E1010_process_tree_v2.py',io.SPEC,'results/E1074/.gitattributes','data/metadata/E1073_text_API_scope_clarification.json']
io.write('data/metadata/E1074_qualification.json',dict(utc=io.now(),status='PASS',checks=checks,owned_PDF_cases=len(cases),both_position_faults=16,actual_source_requests=0,actual_source_PDF_parses=0,bindings={p:io.sha(p)for p in sorted(paths)}));print('E1074 owned two-engine/first4sentinel/text/encryption/bounds/fullframe/semantic/transport/process checks PASS; actual source untouched.')
