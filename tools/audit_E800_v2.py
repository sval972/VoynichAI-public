"""Separate byte and terminal-container checker; no E800 producer imports."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,hashlib,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E800_reference import FIXED,decision,plan
B='results/E800/v1/admission';RAW='data/raw/external_methods/E800'
def now():return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads((R/p).read_text(encoding='utf8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf8') as f:json.dump(v,f,indent=2);f.write('\n')
def frozen():
    out={}
    for name in ['preregistration','code_freeze']:
        for p,h in read('data/metadata/E800_'+name+'.json')['bindings'].items():assert sha(p)==h,p;out[p]=h
    for x in read('data/metadata/E800_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()==x['sha256']
    return out
def process(stem,resultpath=None,success=False):
    x=read(stem+'_launch.json');y=read(resultpath or stem+'_supervisor.json');assert x['child_pid']==y['child_pid'] and x['parent_pid']==y['parent_pid'] and x['command']==y['command'] and x['utc']<=y['utc'] and y['child_ended']
    for label in ['stdout','stderr']:
        row=y[label+'_raw'];assert sha(row['path'])==row['sha256'] and (R/row['path']).stat().st_size==row['bytes']
    if success:assert y['returncode']==0 and not y['timeout']
    return x,y
def reconstruct():
    assert plan(read(B+'/plan.json'));launch,sup=process(B+'/network');d=None;r=None
    if (R/B/'network_start.json').exists():
        start=read(B+'/network_start.json');assert start['pid']==sup['child_pid'] and start['url']==FIXED and launch['utc']<=start['utc']<=sup['utc']
    else:assert sup['timeout'] or sup['returncode']!=0
    if (R/B/'receipt.json').exists():
        r=read(B+'/receipt.json');assert r['url']==FIXED and r['method']=='GET' and r['GET_attempts']==1 and r['redirects_followed']==0 and r['proxy_handler']=='EMPTY_DIRECT_NO_PROXY' and r['credentials_or_cookies'] is False and r['headers_sent']['Accept-Encoding']=='identity'
        body=b''
        if r['body_path']:
            assert r['body_path']==RAW+'/00_entity.bin';body=(R/r['body_path']).read_bytes();assert len(body)==r['bytes'] and hashlib.sha256(body).hexdigest()==r['sha256']
        if r.get('stream'):
            stream=r['stream'];assert stream['retained_bytes']==len(body) and stream['sha256']==hashlib.sha256(body).hexdigest();assert sha(stream['error_graph_path'])==stream['error_graph_sha256']
        d=decision(r,body)
        if not sup['timeout'] and sup['returncode']==0:assert d==read(B+'/decision.json')
    else:assert sup['timeout'] or sup['returncode']!=0
    ready=bool(d and d['PDF_ready'] and not sup['timeout'] and sup['returncode']==0)
    return ready,r,d
def entity():
    bindings=frozen();ready,r,d=reconstruct()
    for folder in [B,RAW]:
        for p in (R/folder).rglob('*'):
            if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    out=dict(utc=now(),status='PASS_SCOPED_ENTITY_RECORDS',PDF_ready=ready,source_path=r['body_path'] if ready else None,decision=d,before_any_PDF_parser=True,bindings=bindings)
    write(B+'/entity_audit.json',out);print(json.dumps(dict(status=out['status'],PDF_ready=ready)))
def final():
    bindings=frozen();ready,r,d=reconstruct();a=read(B+'/entity_audit.json');assert a['status']=='PASS_SCOPED_ENTITY_RECORDS' and a['PDF_ready']==ready
    for p,h in a['bindings'].items():assert sha(p)==h,p;bindings[p]=h
    e0,e1=process(B+'/entity_checker',success=True);assert a['utc']<=e1['utc'];s=read(B+'/summary.json');assert s['all_owned_children_ended'] and not s['deadline_exceeded'] and s['PDF_ready']==ready and s['image_views']==0 and s['text_extraction'] is False and s['work_identity']=='UNREAD'
    admitted=False;count=None;source=RAW+'/00_entity.bin'
    if ready:
        c0,c1=process(B+'/container_child',B+'/container_supervisor.json');assert e1['utc']<=c0['utc'];assert c1['command'][1:4]==['-X','utf8','tools/E800_container.py'] and c1['command'][4:]==[source,B+'/container.json']
        if c1['returncode']==0 and not c1['timeout']:
            from pypdf import PdfReader
            reader=PdfReader(R/source,strict=True);assert not reader.is_encrypted;count=len(reader.pages);assert count>=1 and read(B+'/container.json')==dict(page_count=count,unencrypted=True,no_text_or_page_reading=True)
            p0,p1=process(B+'/pdfinfo_child',B+'/pdfinfo_supervisor.json');assert c1['utc']<=p0['utc'] and Path(p1['command'][1]).resolve()==(R/source).resolve()
            if p1['returncode']==0 and not p1['timeout'] and p1['stdout_UTF8_valid']:
                nums=re.findall(r'^Pages:\s+([0-9]+)\s*$',p1['stdout'],re.M);enc=re.findall(r'^Encrypted:\s+(.+)$',p1['stdout'],re.M);admitted=len(nums)==1 and int(nums[0])==count and len(enc)==1 and enc[0].strip()=='no'
        else:assert not (R/B/'pdfinfo_child_launch.json').exists()
        last=read(B+'/pdfinfo_supervisor.json')['utc'] if (R/B/'pdfinfo_supervisor.json').exists() else c1['utc'];assert last<=s['utc']
    else:
        for name in ['container_child_launch.json','pdfinfo_child_launch.json','container.json']:assert not (R/B/name).exists()
    assert admitted==s['container_ready']
    for tag in ['E800_registration_v1','E800_qualification_v1','E800_freeze_v1','E800_acquisition_v1']:
        g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'];assert s['utc']<=g['finished_utc'] if tag=='E800_acquisition_v1' else True
        for suffix in ['.log','_guard.json']:
            p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=sha(p)
    for folder in [B,RAW]:
        for p in (R/folder).rglob('*'):
            if p.is_file():bindings[p.relative_to(R).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    starts=len(list((R/B).glob('network_start.json')));assert starts<=1 and not (R/'results/E800/v1/render').exists()
    out=dict(utc=now(),status='PASS_SCOPED_PDF_ADMISSION_RECORDS',P0='PASS_SCOPED_PROVENANCE',P1='CHECKSUM_RETAINED_PDF_ENTITY_ONLY' if ready else 'NOT_READY',P2='CONTAINER_ONLY' if admitted else 'NOT_READY',P3='WORK_IDENTITY_UNREAD',source_path=source if ready else None,source_sha256=sha(source) if ready else None,entity_bytes=d['bytes'] if d else None,page_count=count,old_reported_pages=41,count_relation='EQUAL_METADATA_ONLY' if count==41 else 'UNKNOWN',local_network_starts=starts,planned_requests=1,server_GET_delivery='UNKNOWN_UNLESS_HTTP_RESPONSE',no_external_entity_digest=True,bindings=bindings,checked_bindings=len(bindings),original_or_native_or_protected_body=False,text_or_image_or_page_reading=False,external_review=False)
    write('results/E800/v1/independent_audit.json',out);print(json.dumps({k:out[k] for k in ['status','P0','P1','P2','P3','entity_bytes','page_count','checked_bindings']}))
if __name__=='__main__':entity() if sys.argv[1:]==['--entity'] else final() if not sys.argv[1:] else (_ for _ in ()).throw(ValueError('mode'))
