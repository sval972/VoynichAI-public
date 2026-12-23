from pathlib import Path
import sys,hashlib,email.message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E906_io import read,write,sha,now,verify,permit,guard,REG,FREEZE,BASE,RAW,local
from tools.E906_seed import URL,CAP
permit();guard('OP_E906_pipeline_v1');f=read(FREEZE);pipe=read(BASE+'/pipeline.json')
assert pipe['all_owned_children_ended']
bindings={**f['bindings'],FREEZE:sha(FREEZE),BASE+'/pipeline.json':sha(BASE+'/pipeline.json')}
for path in local(BASE+'/run').iterdir():
    if path.is_file():bindings[path.relative_to(R).as_posix()]=sha(path.relative_to(R))
if local(RAW).exists():bindings[RAW]=sha(RAW)
acq=local(BASE+'/run/acquisition.json');missing=[]
if not acq.exists():missing.append('acquisition.json')
elif read(BASE+'/run/acquisition.json')['success']:
    missing +=[role+'.json' for role in ['producer','reference']if not local(BASE+'/run/'+role+'.json').exists()]
process_ready=all(x['returncode']==0 and not x['timed_out']and x['reaped']for x in pipe['actors'])
common=dict(utc=now(),bindings=bindings,all_owned_children_ended=True,
    no_book_image_model_or_native_admission=True,scope='SELECTED_ITEM_METADATA_ONLY')
if missing or not process_ready:
    result=dict(**common,P0='PARTIAL_REQUIRED_CATALOGUE_STAGE_OR_DEADLINE',P1='UNASSESSED',
        prediction_pass=None,missing_original_receipts=missing,actual_HTTP_GET_count=None,
        actual_network_bytes_received=None,metadata=None)
else:
    a=read(BASE+'/run/acquisition.json')
    assert a['URL']==URL and a['request_attempts']==1
    if not a['success']:
        result=dict(**common,P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_SOURCE_UNAVAILABLE',
            prediction_pass=None,metadata=None,acquisition_success=False,error_type=a['error_type'],
            retained_entity_bytes=a['retained_entity_bytes'],receipt_is_not_complete_wire_observation=True)
    else:
        p,q=[read(BASE+'/run/'+role+'.json')for role in ['producer','reference']]
        headers=read(BASE+'/run/response_headers.json');msg=email.message.Message()
        for k,v in headers['headers']:msg[k]=v
        expected=sha(RAW);n=local(RAW).stat().st_size
        lengths=msg.get_all('Content-Length',[])
        length_ok=not lengths or (len(lengths)==1 and lengths[0].isascii()and lengths[0].isdigit()and int(lengths[0])==n)
        checks=dict(exact_source=a['resolved_url']==headers['resolved_url']==URL,
            response200=a['status']==headers['status']==200,MIME=msg.get_content_type()=='application/json',
            identity_encoding=msg.get('Content-Encoding','identity').casefold()in ['','identity'],
            exact_entity=n<=CAP and a['EOF']and a['entity_bytes']==a['retained_entity_bytes']==n and a['stream_SHA256']==a['retained_entity_SHA256']==expected,
            independently_checked_length=length_ok,
            exact_actor_sequence=[v['script']for v in pipe['actors']]==['tools/E906_request.py','tools/E906_extract.py','tools/E906_extract.py'],
            distinct_roles=p['role']=='producer'and q['role']=='reference',
            independent_hashes=p['entity_SHA256']==q['entity_SHA256']==expected and p['entity_bytes']==q['entity_bytes']==n,
            independent_metadata_agree=p['status']==q['status']and p['metadata']==q['metadata'])
        ready=all(checks.values());admitted=ready and p['status']=='SELECTED_ITEM_METADATA_ONLY'
        result=dict(**common,P0='PASS_SCOPED_PROVENANCE'if ready else'NOT_READY_TECHNICAL_GATE',
            P1='SELECTED_ITEM_METADATA_ONLY'if admitted else'NOT_READY_SELECTED_ITEM_JSON',
            prediction_pass=(p['metadata']['selected_original_PDF']is not None)if admitted else None,
            metadata=p['metadata']if admitted else None,gates=checks,acquisition_success=True,
            retained_entity_bytes=n,raw_payload_local_hash_bound_not_clone_availability=True)
write(BASE+'/independent_audit.json',result)
print('E906 original independent final retained; no source metadata values displayed.')
