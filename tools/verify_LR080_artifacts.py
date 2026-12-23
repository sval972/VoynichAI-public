from pathlib import Path
import sys,struct
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for n in ['preregistration','request_freeze','delivery_v2_freeze','framing_freeze','framing_v2_freeze','framing_v2_output_freeze']:verify_bindings(load('data/metadata/LR080_'+n+'.json')['bindings'])
for tag in ['LR080_AUTHENTIC_CONTROL_SOURCE_ACQUISITION','LR080_PERMISSION_AWARE_SOURCE_DELIVERY','LR080_CONTROL_SOURCE_FRAMING_V2']:check_guard(tag)
g=load('logs/storage_resume_2026_10_03/LR080_CONTROL_SOURCE_FRAMING_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
out=Path('results/LR080/v1');f=load(out/'source_fetches_delivery_v2.json');frames=load(out/'FRAMING_V2/source_frames.json')['frames'];assert len(f['requests'])==len(frames)==3;total=0
for r,d in zip(f['requests'],frames,strict=True):
    assert r['status']=='COMPLETE_BODY' and len(r['hops'])==1;h=r['hops'][0];data=Path(h['body']).read_bytes();assert h['status']==200 and not h['capped'] and len(data)==h['bytes']==int(h['headers']['Content-Length']) and sha(h['body'])==h['sha256']==d['source_sha256'] and d['source_bytes']==len(data) and d['role']==r['request']['role'];total+=len(data)
    if d['artifact_id']!='paper_2011':
        text=data.decode('utf8');assert d['valid_UTF8'] and d['starts_UTF8_BOM']==data.startswith(b'\xef\xbb\xbf') and d['NUL_bytes']==data.count(b'\0') and d['LF_bytes']==data.count(b'\n') and d['CR_bytes']==data.count(b'\r') and d['has_final_LF']==data.endswith(b'\n');assert d['source_prefix_comment_lines']==[x for x in text.splitlines()[:12] if x.startswith('##')]
    else:
        assert data[:5]==b'%PDF-' and len(d['rendered_paper_pages'])==2 and [x['pdf_page'] for x in d['rendered_paper_pages']]==[2,7]
        assert 'Pages:           8' in (out/'FRAMING_V2/paper_pdfinfo.txt').read_text(encoding='utf8')
        for img in d['rendered_paper_pages']:
            raw=Path(img['path']).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n' and sha(img['path'])==img['sha256'] and len(raw)==img['bytes'];w,h=struct.unpack('>II',raw[16:24]);assert w>=1000 and h>=1000
assert total==f['total_bytes']==1011165
calls=[load(x) for x in sorted(out.glob('web_call_*.json'))];assert len(calls)==4 and all(isinstance(c['result'],str) and c['result'] for c in calls)
queries=sum(len(c['args'].get('search_query',[])) for c in calls);opens=sum(len(c['args'].get('open',[]))+len(c['args'].get('click',[])) for c in calls);finds=sum(len(c['args'].get('find',[])) for c in calls);assert (queries,opens,finds)==(2,8,2)
original=load(out/'source_fetches.json');assert original['total_bytes']==0 and len(original['requests'])==3 and all(x['hops'][0]['status'] is None and '10013' in x['hops'][0]['error']['message'] for x in original['requests'])
dump(out/'independent_artifact_audit.json',dict(all_complete=True,queries=queries,opens=opens,finds=finds,failed_pre_HTTP_attempts=3,successful_HTTP_bodies=3,source_bytes=total,paper_pages=8,rendered_paper_pages=[2,7],external_manuscript_image_downloads=0,no_cipher_unit_parser_or_model_run=True,source_role='AUTHENTIC_CIPHER_CONTROL_DEVELOPMENT_ENTIRE_WORK',scope='Independent raw response/hash/framing/budget checks, not independent decryption or historical scholarship'));print(dict(source_bytes=total,queries=queries,opens=opens))
