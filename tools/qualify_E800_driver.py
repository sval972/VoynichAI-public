from pathlib import Path
from http.client import HTTPResponse
from urllib.error import URLError
import io as bytesio,sys,json,copy,os,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E800_io as io,E800_contract as p,E800_reference as q
import tools.run_E800 as runner
import tools.audit_E800 as auditor
import src.corpus.http_entity_retention as retention
import src.corpus.retained_transfer as transfer
OUT='results/E800/v1/qualification';cases=[]
def eq(name,a,b):assert a==b,(name,a,b);cases.append(name)
body=b'%PDF-1.7\nsource-free\n%%EOF\n';r=dict(url=p.URL,resolved_url=p.URL,status=200,error=None,content_type='application/pdf',content_encoding='identity',stream=dict(complete=True,eof_seen=True,termination='eof',exception=None,automatic_retry=False,unclassified_error_fragments_appended_to_entity=False,declared_length_matches=True))
eq('valid',p.decision(r,body),q.decision(r,body));assert p.decision(r,body)['PDF_ready']
for key,value in [('url',p.URL+'?x=1'),('resolved_url',p.URL+'/x'),('status',302),('status',403),('status',429),('content_type','text/html'),('content_encoding','gzip'),('error','error')]:
    v=copy.deepcopy(r);v[key]=value;eq('receipt-'+key+str(value),p.decision(v,body),q.decision(v,body));assert not p.decision(v,body)['PDF_ready']
for key,value in [('complete',False),('eof_seen',False),('termination','byte_cap_unverified_end'),('exception',{}),('automatic_retry',True),('unclassified_error_fragments_appended_to_entity',True),('declared_length_matches',False),('declared_length_matches',0)]:
    v=copy.deepcopy(r);v['stream'][key]=value;eq('stream-'+key,p.decision(v,body),q.decision(v,body));assert not p.decision(v,body)['PDF_ready']
for b in [b'',body[:-6],body+b'junk',b'%PDF-1.7\nClientChallenge\n%%EOF',b'%PDF-1.7\ncaptcha\n%%EOF',b' '+body,b'%PDF-1.7\nJavaScript is required\n%%EOF',b'%PDF-'+b'x'*(p.CAP-8)+b'%%EOF']:
    eq('body-'+str(len(cases)),p.decision(r,b),q.decision(r,b));assert not p.decision(r,b)['PDF_ready']
fixed=dict(url=p.URL,method='GET',max_GETs=1,byte_cap=p.CAP,no_redirect=True)
for v,ok in [(fixed,True),({},False),(dict(fixed,max_GETs=2),False),(dict(fixed,url=p.URL+'?x=1'),False),(dict(fixed,no_redirect=False),False)]:
    for fn in [p.plan,q.plan]:
        try:fn(v)
        except ValueError:assert not ok
        else:assert ok
    cases.append('plan'+str(len(cases)))
class Sock:
    def __init__(self,b):self.b=b
    def makefile(self,*a,**k):return bytesio.BytesIO(self.b)
class FakeOpen:
    def __init__(self,mode):self.mode=mode
    def open(self,request,timeout):
        assert request.full_url==p.URL and request.method=='GET' and timeout==45
        if self.mode=='outer_error':raise URLError('source-free socket failure')
        b=(R/'results/E799/v1/qualification/source_free.pdf').read_bytes() if self.mode=='positive' else body
        if self.mode=='bad_container':b=b'%PDF-1.7\ninvalid container\n%%EOF\n'
        if self.mode=='challenge':b=b'ClientChallenge'
        if self.mode=='cap':b=b'x'*65
        status='302 Found' if self.mode=='redirect' else '200 OK';length=len(b)+10 if self.mode=='length_mismatch' else len(b)
        wire=('HTTP/1.1 '+status+'\r\nContent-Type: application/pdf\r\nContent-Length: '+str(length)+'\r\n\r\n').encode()+b
        response=HTTPResponse(Sock(wire));response.begin();response.geturl=lambda:p.URL;return response
saved=(io.R,io.verify,auditor.R,retention.ROOT,transfer.ROOT,runner.build_opener,runner.CAP);drivers=[]
for mode in ['positive','bad_container','outer_error','cap','length_mismatch','challenge','redirect','worker_failed_before_start']:
    root=R/OUT/('source_free_'+mode);(root/io.BASE).mkdir(parents=True);(root/io.RAW).mkdir(parents=True);(root/'data/metadata').mkdir(parents=True);(root/'logs/storage_resume_2026_10_03').mkdir(parents=True)
    io.R=root;io.verify=lambda:None;auditor.R=root;retention.ROOT=transfer.ROOT=root;runner.build_opener=lambda *a,**k:FakeOpen(mode);runner.CAP=64 if mode=='cap' else p.CAP
    try:
        io.write('data/metadata/E800_preregistration.json',dict(bindings={}));io.write('data/metadata/E800_code_freeze.json',dict(bindings={},runtime_files=[]));io.write(io.BASE+'/plan.json',fixed)
        def synthetic_super(stem,command,pid,returncode=0,resultpath=None):
            launch=io.BASE+'/'+stem+'_launch.json';io.write(launch,dict(utc=io.now(),child_pid=pid,parent_pid=os.getpid(),command=command))
            return launch
        launch=synthetic_super('network',['source-free-network'],os.getpid())
        if mode!='worker_failed_before_start':runner.worker()
        def finish(stem,command,pid,returncode=0,resultpath=None):
            out=dict(utc=io.now(),child_pid=pid,parent_pid=os.getpid(),command=command,returncode=returncode,timeout=False,child_ended=True)
            for label in ['stdout','stderr']:
                path=io.BASE+'/'+stem+'_'+label+'.bin';io.local(path).write_bytes(b'');out[label]='';out[label+'_UTF8_valid']=True;out[label+'_raw']=dict(path=path,bytes=0,sha256=hashlib.sha256(b'').hexdigest())
            io.write(resultpath or io.BASE+'/'+stem+'_supervisor.json',out);return out
        finish('network',['source-free-network'],os.getpid(),1 if mode=='worker_failed_before_start' else 0)
        if mode!='worker_failed_before_start':
            receipt=io.read(io.BASE+'/receipt.json');b=io.local(receipt['body_path']).read_bytes() if receipt['body_path'] else b'';d=p.decision(receipt,b);io.write(io.BASE+'/decision.json',d)
            eq('driverdecision-'+mode,d,q.decision(receipt,b))
        synthetic_super('entity_checker',['source-free-entity-checker'],os.getpid());auditor.entity();finish('entity_checker',['source-free-entity-checker'],os.getpid());a=io.read(io.BASE+'/entity_audit.json');container=False
        if a['PDF_ready']:
            source=a['source_path'];command=[io.BUNDLED,'-X','utf8',str(R/'tools/E800_container.py'),str(io.local(source)),str(io.local(io.BASE+'/container.json'))]
            result=io.owned(command,io.BASE+'/container_child',30)
            # The real fixture command uses absolute in-project paths; audit the
            # equivalent frozen production argument form as explicitly synthetic.
            production=[io.BUNDLED,'-X','utf8','tools/E800_container.py',source,io.BASE+'/container.json'];lp=io.read(io.BASE+'/container_child_launch.json');lp['command']=production
            (root/io.BASE/'container_child_launch.json').write_text(json.dumps(lp));result['command']=production;io.write(io.BASE+'/container_supervisor.json',result)
            if result['returncode']==0:
                result=io.owned([io.PDFINFO,str(io.local(source))],io.BASE+'/pdfinfo_child',30);io.write(io.BASE+'/pdfinfo_supervisor.json',result);assert result['returncode']==0;container=True
        io.write(io.BASE+'/summary.json',dict(utc=io.now(),PDF_ready=a['PDF_ready'],container_ready=container,all_owned_children_ended=True,seconds=0,deadline_exceeded=False,image_views=0,text_extraction=False,work_identity='UNREAD'))
        for tag in ['E800_registration_v1','E800_qualification_v1','E800_freeze_v1','E800_acquisition_v1']:
            io.write('logs/storage_resume_2026_10_03/'+tag+'_guard.json',dict(worker_returncode=0,stop_reason=None,storage_events=[],finished_utc=io.now()));(root/'logs/storage_resume_2026_10_03'/str(tag+'.log')).write_text('SOURCE_FREE\n')
        auditor.final();out=io.read('results/E800/v1/independent_audit.json');assert out['P2']==('CONTAINER_ONLY' if mode=='positive' else 'NOT_READY');assert out['P1']==('CHECKSUM_RETAINED_PDF_ENTITY_ONLY' if mode in ['positive','bad_container'] else 'NOT_READY')
        drivers.append(dict(mode=mode,path=root.relative_to(R).as_posix(),actual_worker_entity_and_final=True,source_free=True,synthetic_network_no_live_socket=True,real_parser_and_pdfinfo_attempts=a['PDF_ready'],synthetic_production_command_annotation=True))
    finally:io.R,io.verify,auditor.R,retention.ROOT,transfer.ROOT,runner.build_opener,runner.CAP=saved
processes=[]
for name,command,limit,code,timed in [('success',[sys.executable,'-c','print("ok")'],10,0,False),('failure',[sys.executable,'-c','raise SystemExit(7)'],10,7,False),('timeout',[sys.executable,'-c','import time;time.sleep(30)'],.2,None,True)]:
    x=io.owned(command,OUT+'/'+name,limit);io.write(OUT+'/'+name+'_supervisor.json',x);assert x['child_ended'] and x['timeout']==timed and (code is None or x['returncode']==code);processes.append(name)
try:io.owned([sys.executable,'-c','raise SystemExit(99)'],OUT+'/success',10)
except AssertionError:cases.append('exclusive-path-no-launch')
else:raise AssertionError('exclusive collision accepted')
for path in R.glob('tools/*E800*.py'):ast.parse(path.read_text(encoding='utf8'),filename=str(path))
io.write('results/E800/v1/qualification.json',dict(utc=io.now(),status='PASS',no_network=True,source_free=True,cases=cases,case_count=len(cases),actual_synthetic_worker_entity_final_drivers=drivers,actual_owned_process_cases=processes,small_worker_cap_fixture_bytes=64,actual_32MiB_boundary_not_streamed=True,finite_checks_not_wire_or_historical_proof=True))
print(json.dumps(dict(status='PASS',cases=len(cases),actual_drivers=len(drivers),actual_process_cases=len(processes))))
