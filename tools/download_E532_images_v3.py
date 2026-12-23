from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
import sys,os,time,json,threading,urllib.request,urllib.error,shutil,msvcrt,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from src.corpus.range_chunk_integrity import validate_response,verify_chunk,assemble
from src.corpus.mixed_range_plan import mixed_ranges
from src.corpus.range_checkpoint_set import reconcile
from src.corpus.source_resume_policy import may_resume
p=load('data/metadata/E532_preregistration_v3.json');verify_bindings(p['bindings']);root=Path.cwd().resolve();raw=Path('data/raw/E532_image_bundle');out=Path('results/E532/v3');chunks=raw/'chunks_v3';receipts=out/'chunk_receipts'
for directory in [out,chunks,receipts]:directory.mkdir(parents=True,exist_ok=True)
assert shutil.disk_usage(raw).free>=p['minimum_free_bytes'];lease=(raw/'writer.lease').open('a+b')
if lease.tell()==0:lease.write(b'0');lease.flush()
lease.seek(0);msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
attempt=1
while (out/f'attempt_{attempt:03d}_run.json').exists():attempt+=1
runpath=out/f'attempt_{attempt:03d}_run.json';start=time.monotonic();deadline=start+p['maximum_seconds'];stop=threading.Event();counter_lock=threading.Lock();requests=0;records=[];reason=None;status='CHECKPOINTED_INCOMPLETE';total=p['file']['size'];plan=mixed_ranges(p['prefix_chunks'],total,p['chunk_bytes']);URL=p['file']['links']['self']
dump(runpath,dict(status='ACTIVE_BYTE_ACQUISITION',attempt=attempt,pid=os.getpid(),started_utc=datetime.now(timezone.utc).isoformat(),parallel_workers=2,no_archive_decoding=True))
def exclusive(path,value):
    with Path(path).open('x',encoding='utf8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def progress(stage):
    state=reconcile(plan,records);value=dict(stage=stage,attempt=attempt,utc=datetime.now(timezone.utc).isoformat(),complete_chunks=len(records),durable_bytes=state['durable_bytes'],contiguous_prefix_bytes=state['contiguous_prefix_bytes'],total_bytes=total,requests_this_attempt=requests,seconds=time.monotonic()-start,parallel_workers=2,no_archive_or_pixels_decoded=True);temporary=out/f'progress_attempt_{attempt:03d}.tmp';temporary.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8');os.replace(temporary,out/'progress.json')
    with (out/'progress_events.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(value,separators=(',',':'))+'\n')
class StrictRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        if not resource_allowed(URL,newurl):raise ValueError('Redirect outside exact source')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def blocked():return stop.is_set() or Path(p['stop_marker']).exists() or time.monotonic()>=deadline
def fetch(index):
    global requests
    left,right=plan[index]
    for trial in range(1,4):
        if blocked():return dict(status='STOPPED_BEFORE_REQUEST',index=index)
        with counter_lock:
            if requests>=p['max_requests']:return dict(status='REQUEST_BOUND',index=index)
            requests+=1
        t=time.monotonic();part=chunks/f'chunk_{index:04d}_attempt_{attempt:03d}_try_{trial}.partial';complete=chunks/f'chunk_{index:04d}_{left:010d}_{right:010d}.bin';assert not part.exists() and not complete.exists();response=None;headers={'User-Agent':'VoynichAI bounded two-request raw-source preservation','Range':f'bytes={left}-{right}','Accept-Encoding':'identity','If-Range':p['if_range_last_modified']};row=dict(index=index,start=left,end=right,attempt=attempt,trial=trial,request_url=URL,request_headers=headers,partial_path=part.as_posix(),started_utc=datetime.now(timezone.utc).isoformat())
        try:
            req=urllib.request.Request(URL,headers=headers)
            try:response=urllib.request.build_opener(StrictRedirect()).open(req,timeout=30)
            except urllib.error.HTTPError as error:response=error
            row.update(HTTP_status=response.status,response_headers=dict(response.headers),seconds_to_headers=time.monotonic()-t);exclusive(out/f'attempt_{attempt:03d}_chunk_{index:04d}_try_{trial}_headers.json',row);validate_response(response.status,dict(response.headers),left,right,total)
            with response,part.open('xb') as f:copy_body(response,f,right-left+1,deadline);f.flush();os.fsync(f.fileno())
            digest=verify_chunk(part,left,right);part.rename(complete);row.update(status='COMPLETE_RANGE_CHECKPOINT',raw_path=complete.as_posix(),sha256=digest,bytes=right-left+1,request_seconds=time.monotonic()-t);return row
        except Exception as error:
            if response is not None:response.close()
            row.update(status='FAILED_OR_PARTIAL_RANGE',error=dict(type=type(error).__name__,message=str(error)),request_seconds=time.monotonic()-t)
            if part.exists():row.update(partial_bytes=part.stat().st_size,partial_sha256=sha(part))
            exclusive(out/f'attempt_{attempt:03d}_chunk_{index:04d}_try_{trial}_failure.json',row)
            transport=may_resume(dict(status='CHECKPOINTED_INCOMPLETE',reason='NETWORK_RANGE_OR_INTEGRITY_EXCEPTION'),row)
            if not transport:return dict(status='NONTRANSPORT_FAILURE',index=index,failure=row)
            if trial==3:return dict(status='TRANSPORT_EXHAUSTED',index=index,failure=row)
            for _ in range(5*trial):
                if blocked():return dict(status='STOPPED_DURING_BACKOFF',index=index)
                time.sleep(1)
    raise AssertionError('Unreachable retry state')
try:
    assert not (out/'ready_source_manifest.json').exists()
    fixture=subprocess.run([sys.executable,'-m','unittest','tests.test_range_chunk_integrity','tests.test_mixed_range_plan','tests.test_source_resume_policy','tests.test_range_checkpoint_set'],capture_output=True,text=True);(out/f'attempt_{attempt:03d}_fixtures.stderr.txt').write_text(fixture.stderr,encoding='utf8');assert fixture.returncode==0 and 'Ran 29 tests' in fixture.stderr
    for index,(left,right) in enumerate(plan):
        if index<len(p['prefix_chunks']):r=p['prefix_chunks'][index];path=Path(r['raw_path']);verify_chunk(path,left,right,r['sha256']);records.append(r);continue
        path=chunks/f'chunk_{index:04d}_{left:010d}_{right:010d}.bin';receipt=receipts/f'chunk_{index:04d}.json'
        if path.exists() or receipt.exists():
            assert path.exists() and receipt.exists();r=load(receipt);assert r['index']==index and r['raw_path']==path.as_posix();verify_chunk(path,left,right,r['sha256']);records.append(r)
    state=reconcile(plan,records);progress('RESUMED_HASHED_CHECKPOINT_SET');missing=iter(state['missing_indices']);failures=[]
    with ThreadPoolExecutor(max_workers=2) as executor:
        pending={}
        def schedule():
            while len(pending)<2 and not blocked():
                index=next(missing,None)
                if index is None:break
                pending[executor.submit(fetch,index)]=index
        schedule()
        while pending:
            done,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in sorted(done,key=lambda f:pending[f]):
                index=pending.pop(future)
                try:r=future.result()
                except BaseException:stop.set();raise
                if r['status']=='COMPLETE_RANGE_CHECKPOINT':exclusive(receipts/f'chunk_{index:04d}.json',r);records.append(r);progress('COMPLETE_RANGE_CHECKPOINT');print(dict(index=index,complete_chunks=len(records),durable_bytes=sum(v['bytes'] for v in records),seconds=time.monotonic()-start),flush=True)
                else:failures.append(r);stop.set()
            schedule()
    state=reconcile(plan,records)
    if failures:reason='NONTRANSPORT_INTEGRITY_EXCEPTION' if any(r['status']=='NONTRANSPORT_FAILURE' for r in failures) else 'NETWORK_RANGE_OR_INTEGRITY_EXCEPTION' if any(r['status']=='TRANSPORT_EXHAUSTED' for r in failures) else 'PHASE_REQUEST_OR_STOP_BOUND';exclusive(out/f'attempt_{attempt:03d}_incomplete_workers.json',failures)
    elif Path(p['stop_marker']).exists():reason='EXPLICIT_STOP_MARKER'
    elif time.monotonic()>=deadline:reason='FOUR_HOUR_PHASE_BOUND'
    if state['complete']:
        progress('ASSEMBLING_AND_CHECKING_SOURCE');assembly=next((raw/f'assembly_v3_attempt_{i:03d}.partial' for i in range(1,100) if not (raw/f'assembly_v3_attempt_{i:03d}.partial').exists()),None);assert assembly is not None;verified=assemble(state['records'],assembly,total,p['file']['checksum'].removeprefix('md5:'));final=raw/'images.tar.gz';assert not final.exists();assembly.rename(final);exclusive(out/'ready_source_manifest.json',dict(status='VERIFIED_COMPRESSED_SOURCE_ONLY',acquisition_version=3,source_URL=URL,published_checksum=p['file']['checksum'],raw_path=final.as_posix(),**verified,chunks=state['records'],completed_utc=datetime.now(timezone.utc).isoformat(),no_archive_or_native_pixel_decode=True,raw_binaries_Git_ignored_preserved_locally=True));status='VERIFIED_COMPRESSED_SOURCE_ONLY';reason=None
except BaseException as error:
    stop.set();reason='CHECKPOINT_OR_ASSEMBLY_EXCEPTION';exclusive(out/f'attempt_{attempt:03d}_failure.json',dict(type=type(error).__name__,message=str(error),complete_chunks=len(records),source_bytes_preserved=True));raise
finally:
    progress(status);dump(runpath,dict(status=status,attempt=attempt,reason=reason,requests=requests,complete_chunks=len(records),durable_bytes=sum(r['bytes'] for r in records),seconds=time.monotonic()-start,parallel_workers=2,no_archive_or_native_pixels_decoded=True));lease.seek(0);msvcrt.locking(lease.fileno(),msvcrt.LK_UNLCK,1);lease.close()
print(dict(status=status,reason=reason,chunks=len(records),seconds=time.monotonic()-start),flush=True)
