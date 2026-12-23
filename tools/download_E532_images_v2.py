from pathlib import Path
from datetime import datetime,timezone
import sys,os,json,time,urllib.request,urllib.error,hashlib,subprocess,shutil,msvcrt
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E464_capped_metadata import resource_allowed,copy_body
from src.corpus.range_chunk_integrity import validate_response,verify_chunk,assemble
from src.corpus.mixed_range_plan import mixed_ranges
p=load('data/metadata/E532_preregistration_v2.json');verify_bindings(p['bindings']);root=Path.cwd().resolve();raw=Path('data/raw/E532_image_bundle');o=Path('results/E532/v2');chunks=raw/'chunks_v2';receipts=o/'chunk_receipts';raw.mkdir(parents=True,exist_ok=True);o.mkdir(parents=True,exist_ok=True);chunks.mkdir(exist_ok=True);receipts.mkdir(exist_ok=True);assert raw.resolve().is_relative_to(root) and shutil.disk_usage(raw).free>=p['minimum_free_bytes'];lease=(raw/'writer.lease').open('a+b')
if lease.tell()==0:lease.write(b'0');lease.flush()
lease.seek(0);msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
start=time.monotonic();attempt=1
while (o/f'attempt_{attempt:03d}_run.json').exists():attempt+=1
runpath=o/f'attempt_{attempt:03d}_run.json';dump(runpath,dict(status='ACTIVE_BYTE_ACQUISITION',attempt=attempt,started_utc=datetime.now(timezone.utc).isoformat(),pid=os.getpid(),no_archive_decoding=True));q=subprocess.run([sys.executable,'-m','unittest','tests.test_range_chunk_integrity','tests.test_mixed_range_plan'],capture_output=True,text=True);(o/f'attempt_{attempt:03d}_fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 16 tests' in q.stderr;records=[];requests=0;status='CHECKPOINTED_INCOMPLETE';reason=None;url=p['file']['links']['self'];total=p['file']['size'];deadline=start+p['maximum_seconds']
def exclusive_dump(path,value):
 with Path(path).open('x',encoding='utf8') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
def progress(stage):
 durable=sum(r['end']-r['start']+1 for r in records);value=dict(stage=stage,attempt=attempt,utc=datetime.now(timezone.utc).isoformat(),complete_chunks=len(records),durable_bytes=durable,total_bytes=total,requests_this_attempt=requests,seconds=time.monotonic()-start,no_archive_or_pixels_decoded=True);tmp=o/f'progress_attempt_{attempt:03d}.tmp';tmp.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8');os.replace(tmp,o/'progress.json')
 with (o/'progress_events.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(value,separators=(',',':'))+'\n')
class Redirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  if not resource_allowed(url,newurl):raise ValueError('Redirect outside exact source')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
try:
 if (o/'ready_source_manifest.json').exists():raise ValueError('Existing ready source must not be overwritten')
 for index,(left,right) in enumerate(mixed_ranges(p['prefix_chunks'],total,p['chunk_bytes'])):
  complete=Path(p['prefix_chunks'][index]['raw_path']) if index<len(p['prefix_chunks']) else chunks/f'chunk_{index:04d}_{left:010d}_{right:010d}.bin';receiptpath=Path(p['prefix_receipt_paths'][index]) if index<len(p['prefix_chunks']) else receipts/f'chunk_{index:04d}.json'
  if complete.exists() or receiptpath.exists():
   assert complete.exists() and receiptpath.exists();r=load(receiptpath);assert r['start']==left and r['end']==right and r['raw_path']==complete.as_posix();assert index>=len(p['prefix_chunks']) or r==p['prefix_chunks'][index];verify_chunk(complete,left,right,r['sha256']);records.append(r);progress('RESUMED_COMPLETE_CHECKPOINT');continue
  if Path(p['stop_marker']).exists():reason='EXPLICIT_STOP_MARKER';break
  if time.monotonic()>deadline:reason='FOUR_HOUR_PHASE_BOUND';break
  assert requests<p['max_requests'];requests+=1;part=chunks/f'chunk_{index:04d}_attempt_{attempt:03d}.partial';assert not part.exists();headers={'User-Agent':'VoynichAI resumable public raw image-source preservation','Range':f'bytes={left}-{right}','Accept-Encoding':'identity'}
  if p['if_range_last_modified']:headers['If-Range']=p['if_range_last_modified']
  request_started=time.monotonic();response=None;r=dict(index=index,start=left,end=right,request_url=url,request_headers=headers,attempt=attempt,started_utc=datetime.now(timezone.utc).isoformat(),status='INCOMPLETE',partial_path=part.as_posix());headerpath=o/f'attempt_{attempt:03d}_chunk_{index:04d}_headers.json'
  try:
   req=urllib.request.Request(url,headers=headers)
   try:response=urllib.request.build_opener(Redirect()).open(req,timeout=30)
   except urllib.error.HTTPError as e:response=e
   r.update(HTTP_status=response.status,response_headers=dict(response.headers),seconds_to_headers=time.monotonic()-request_started);exclusive_dump(headerpath,r);validate_response(response.status,dict(response.headers),left,right,total)
   with response,part.open('xb') as f:copy_body(response,f,right-left+1,deadline);f.flush();os.fsync(f.fileno())
   digest=verify_chunk(part,left,right)
   if index==0:
    with part.open('rb') as f:assert f.read(1048576)==Path('data/raw/E531_image_archive_probe/bytes_0_1048575.bin').read_bytes()
   assert not complete.exists();part.rename(complete);r.update(status='COMPLETE_RANGE_CHECKPOINT',raw_path=complete.as_posix(),sha256=digest,bytes=right-left+1,request_seconds=time.monotonic()-request_started);exclusive_dump(receiptpath,r);records.append(r);progress('COMPLETE_RANGE_CHECKPOINT');print(dict(chunks=len(records),durable_bytes=sum(v['bytes'] for v in records),total_bytes=total,seconds=time.monotonic()-start),flush=True)
  except Exception as error:
   if response is not None:response.close()
   r.update(status='FAILED_OR_PARTIAL_RANGE',error=dict(type=type(error).__name__,message=str(error)),request_seconds=time.monotonic()-request_started)
   if part.exists():r.update(partial_bytes=part.stat().st_size,partial_sha256=sha(part))
   exclusive_dump(o/f'attempt_{attempt:03d}_chunk_{index:04d}_failure.json',r);reason='NETWORK_RANGE_OR_INTEGRITY_EXCEPTION';break
 if len(records)==len(mixed_ranges(p['prefix_chunks'],total,p['chunk_bytes'])):
  progress('ASSEMBLING_AND_CHECKING_SOURCE');assembly=None
  for i in range(1,4):
   candidate=raw/f'assembly_v2_attempt_{i:03d}.partial'
   if not candidate.exists():assembly=candidate;break
  assert assembly is not None;verified=assemble(records,assembly,total,p['file']['checksum'].removeprefix('md5:'));final=raw/'images.tar.gz';assert not final.exists();assembly.rename(final);manifest=dict(acquisition_version=2,inherited_prefix_chunks=len(p['prefix_chunks']),status='VERIFIED_COMPRESSED_SOURCE_ONLY',source_URL=url,published_checksum=p['file']['checksum'],raw_path=final.as_posix(),**verified,chunks=records,completed_utc=datetime.now(timezone.utc).isoformat(),no_archive_or_native_pixel_decode=True,raw_binaries_Git_ignored_preserved_locally=True);exclusive_dump(o/'ready_source_manifest.json',manifest);status='VERIFIED_COMPRESSED_SOURCE_ONLY';progress(status)
except Exception as error:reason='CHECKPOINT_OR_ASSEMBLY_EXCEPTION';exclusive_dump(o/f'attempt_{attempt:03d}_failure.json',dict(type=type(error).__name__,message=str(error),complete_chunks=len(records),source_bytes_preserved=True))
finally:
 progress(status);dump(runpath,dict(status=status,attempt=attempt,reason=reason,requests=requests,complete_chunks=len(records),durable_bytes=sum(r['end']-r['start']+1 for r in records),seconds=time.monotonic()-start,no_archive_or_native_pixels_decoded=True));msvcrt.locking(lease.fileno(),msvcrt.LK_UNLCK,1);lease.close()
print(dict(status=status,reason=reason,chunks=len(records),seconds=time.monotonic()-start),flush=True)
