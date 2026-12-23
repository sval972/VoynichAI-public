from tools import E850_io as io,E850_reference_v2 as q
from tools.E850_entity_hash_v3 import audit
from tools.LR154_verify import process
def check(out,raw):
 start=io.read(out+'/start.json');end=io.read(out+'/summary.json');q.plan(io.read(out+'/plan.json'),out);last=start['utc'];count=0;started=[];analyses=[];required=True;GETs=0
 for a in [0,1]:
  nstem=out+f'/network_{a:02}'
  if not io.local(nstem+'_launch.json').exists():break
  if a:assert analyses[0]['ready']is True
  l,n=process(nstem,[io.WORKER,'-X','utf8','tools/E850_request.py',str(a),out,raw],start['parent_pid'],90,last,end['utc']);last=n['utc'];count+=1;started.append(a)
  if n['returncode']!=0 or n['timeout']:required=False;break
  ns=io.read(out+f'/network_{a:02}_start.json');nc=io.read(out+f'/network_{a:02}_completion.json');assert ns['pid']==n['child_pid'] and ns['parent_pid']==start['parent_pid'] and l['utc']<=ns['utc']<=nc['utc']<=n['utc']
  estem=out+f'/check_{a:02}'
  if not io.local(estem+'_launch.json').exists():required=False;break
  el,e=process(estem,[io.WORKER,'-X','utf8','tools/E850_entity_hash_worker_v3.py',str(a),out,raw],start['parent_pid'],30,last,end['utc']);last=e['utc'];count+=1
  if e['returncode']!=0 or e['timeout']:required=False;break
  ap=out+f'/asset_{a:02}_audit.json'
  if not io.local(ap).exists():required=False;break
  original=io.read(ap);expected=audit(out,raw,a,out+f'/final_reference_hash_{a:02}');GETs+=expected['request_count'];assert el['utc']<=original['utc']<=e['utc'] and original['value']==expected and original['value']['ready']is expected['ready']
  pp=out+f'/analysis_{a:02}.json'
  if not io.local(pp).exists():required=False;break
  p=io.read(pp);edition=raw+('/book.pdf' if a==0 else '/scandata.xml') if expected['ready'] else None
  if edition:assert io.local(edition).read_bytes()==io.local(expected['final_body_path']).read_bytes() and io.sha(edition)==expected['actual_hashes']['SHA256']
  value=dict(**expected,byte_edition=edition,producer_hashes=expected['actual_hashes'] if expected['ready'] else None);assert p['value']==value and p['value']['ready']is expected['ready'] and e['utc']<=p['utc']<=end['utc'];analyses.append(value)
  if not value['ready']:break
 complete=required and (len(analyses)==2 or len(analyses)==1 and not analyses[0]['ready']) and end['seconds']<=300
 assert end['assets_started']==started and end['analyses']==analyses and end['owned_children_started']==count and end['all_owned_children_ended'] and end['retries_substitutions_parsing_text_pixels_model_native']==0 and end['required_stages_complete']==complete and GETs<=6
 intents=list(io.local(out).glob('hop_*_start.json'));assert len(intents)<=6
 for ip in intents:
  h=io.read(ip.relative_to(io.R));assert type(h['asset'])is int and h['asset']in started and type(h['hop'])is int and 0<=h['hop']<=2
 P1='DECLARED_FILE_BYTES_ONLY' if len(analyses)==2 and all(v['ready'] for v in analyses) else 'PDF_BYTES_ONLY_SCANDATA_NOT_ADMITTED' if analyses and analyses[0]['ready'] else 'NOT_READY'
 return dict(P0='PASS_SCOPED_PROVENANCE' if complete else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1=P1,P2='NO_PDF_XML_PARSE_OR_PIXEL_REVIEW',P3='NO_MODEL_OR_NATIVE_ADMISSION',analyses=analyses,GET_intents_started=len(intents),verified_GETs_in_completed_assets=GETs,assets_started=started,all_owned_children_ended=True)
