from pathlib import Path
from datetime import datetime,timezone
from unittest.mock import patch
from io import BytesIO
import sys,runpy,threading,hashlib,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E532_pipeline_v3_qualification_binding.json');verify_bindings(p['bindings']);out=Path('results/E532/qualification_v3');out.mkdir(parents=True,exist_ok=False);cache=Path('cache/E532_pipeline_qualification');cache.mkdir(parents=True,exist_ok=True);source=Path('tools/download_E532_images_v3.py').read_text(encoding='utf8');payload=bytes(range(16));results=[]
class Response(BytesIO):
    def __init__(self,data,headers):super().__init__(data);self.status=206;self.headers=headers
class FakeOpener:
    def __init__(self,fault,calls,guard):self.fault=fault;self.calls=calls;self.guard=guard
    def open(self,req,timeout):
        assert req.full_url=='https://example.invalid/frozen-source' and timeout==30
        left,right=map(int,re.fullmatch(r'bytes=(\d+)-(\d+)',req.get_header('Range')).groups());index=left//4
        with self.guard:self.calls[index]=self.calls.get(index,0)+1;trial=self.calls[index]
        threading.Event().wait(.04 if index==0 else .001)
        data=payload[left:right+1];content_range=f'bytes {left}-{right}/{len(payload)}'
        if self.fault=='SHORT_ONCE' and index==1 and trial==1:data=data[:-1]
        if self.fault=='SHORT_ALWAYS' and index==1:data=data[:-1]
        if self.fault=='BAD_RANGE' and index==1:content_range='bytes 99-100/999'
        return Response(data,{'Content-Range':content_range,'Content-Length':str(right-left+1),'Content-Encoding':'identity'})
def run_case(case,fault,precondition=None,resume=False):
    folder=cache/case;raw=folder/'raw';destination=out/case;raw.mkdir(parents=True,exist_ok=True);config=folder/'preregistration.json';driver=folder/'driver.py';marker=folder/'STOP';calls={};guard=threading.Lock()
    if not resume:
        params=dict(bindings={},minimum_free_bytes=0,prefix_chunks=[],prefix_receipt_paths=[],file=dict(size=16,checksum='md5:'+hashlib.md5(payload).hexdigest(),links=dict(self='https://example.invalid/frozen-source')),chunk_bytes=4,maximum_seconds=30,max_requests=100,if_range_last_modified='synthetic',stop_marker=marker.as_posix());dump(config,params)
        replacements={'data/metadata/E532_preregistration_v3.json':config.as_posix(),'data/raw/E532_image_bundle':raw.as_posix(),'results/E532/v3':destination.as_posix()};code=source
        for old,new in replacements.items():assert old in code;code=code.replace(old,new)
        driver.write_text(code,encoding='utf8');dump(folder/'derivation.json',dict(production_source_sha256=sha('tools/download_E532_images_v3.py'),path_replacements_only=replacements,driver_sha256=sha(driver)))
    if precondition=='STOP':marker.write_text('SYNTHETIC_STOP\n',encoding='utf8')
    if precondition=='ORPHAN':
        chunks=raw/'chunks_v3';chunks.mkdir(exist_ok=True);(chunks/'chunk_0001_0000000004_0000000007.bin').write_bytes(payload[4:8])
    error=None
    with patch('urllib.request.build_opener',side_effect=lambda *_:FakeOpener(fault,calls,guard)),patch('time.sleep',return_value=None):
        try:runpy.run_path(driver.as_posix(),run_name='__main__')
        except BaseException as failure:error=dict(type=type(failure).__name__,message=str(failure))
    run=load(sorted(destination.glob('attempt_*_run.json'))[-1]);final=raw/'images.tar.gz';full=final.read_bytes() if final.exists() else None
    result=dict(case=case,fault=fault,resume=resume,calls=calls,run=run,error=error,assembled_correct=(full==payload),final_exists=final.exists())
    if fault in ['NONE','SHORT_ONCE'] and precondition is None:assert run['status']=='VERIFIED_COMPRESSED_SOURCE_ONLY' and full==payload and error is None
    if fault in ['BAD_RANGE','SHORT_ALWAYS']:assert run['status']=='CHECKPOINTED_INCOMPLETE' and not final.exists() and run['complete_chunks']>=1
    if precondition=='STOP':assert calls=={} and run['reason']=='EXPLICIT_STOP_MARKER' and not final.exists()
    if precondition=='ORPHAN':assert calls=={} and error is not None and (raw/'chunks_v3/chunk_0001_0000000004_0000000007.bin').read_bytes()==payload[4:8]
    results.append(result);dump(out/'case_progress.json',results)
run_case('normal_out_of_order','NONE')
run_case('short_once','SHORT_ONCE')
run_case('bad_range_then_resume','BAD_RANGE')
run_case('bad_range_then_resume','NONE',resume=True)
run_case('short_exhaust_then_resume','SHORT_ALWAYS')
run_case('short_exhaust_then_resume','NONE',resume=True)
run_case('explicit_stop','NONE','STOP')
run_case('orphan_refusal','NONE','ORPHAN')
progress=[__import__('json').loads(line) for line in (out/'normal_out_of_order/progress_events.jsonl').read_text().splitlines()];assert any(row['durable_bytes']>row['contiguous_prefix_bytes'] for row in progress)
dump(out/'summary.json',dict(status='pass_sourcefree_production_driver_path_substitution_only',cases=len(results),source_bytes=16,exact_source_SHA256=hashlib.sha256(payload).hexdigest(),out_of_order_hole_preserved=True,failures_resume_without_discarding_complete_bytes=True,partial_and_orphan_bytes_not_assembled=True,network_requests=0,native_source_bytes=0,standard_library_network_and_sleep_patched=True))
