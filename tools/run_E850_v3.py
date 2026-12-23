from pathlib import Path
import sys,time,os,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io,E850_contract as p
def pipeline(out,raw,owner=io.owned,clock=time.monotonic,fixture_assets=None):
 io.local(out).mkdir(exist_ok=False);io.local(raw).mkdir(parents=True,exist_ok=False);begin=clock();io.write(out+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),deadline_seconds=300,max_GETs=6));io.write(out+'/plan.json',p.plan(out,fixture_assets));assets=p.check_plan(io.read(out+'/plan.json'),out);children=[];analyses=[];started=[];reason='TOTAL_DEADLINE';failed=False
 for asset in [0,1]:
  if asset and not analyses[0]['ready']:break
  for stage,script,cap in [('network','E850_request',90),('check','E850_entity_hash_worker_v3',30)]:
   left=300-(clock()-begin)
   if left<=0:failed=True;reason='TOTAL_DEADLINE';break
   stem=out+f'/{stage}_{asset:02}';s=owner([io.WORKER,'-X','utf8','tools/'+script+'.py',str(asset),out,raw],stem,min(cap,left));children.append(s);io.write(stem+'_supervisor.json',s)
   if stage=='network':started.append(asset)
   if s['returncode']!=0 or s['timeout']:failed=True;reason='REQUIRED_STAGE_FAILED';break
  if failed:break
  if 300-(clock()-begin)<=0:failed=True;reason='TOTAL_DEADLINE';break
  path=out+f'/asset_{asset:02}_audit.json'
  if not io.local(path).exists():failed=True;reason='REQUIRED_AUDIT_MISSING';break
  v=io.read(path)['value'];ready=v['ready'];edition=None;h=None
  if ready:
   body=io.local(v['final_body_path']).read_bytes();ready,h=p.file_ready(io.read(out+f'/receipt_{asset:02}_'+f'{len(v["hop_metadata"])-1:02}'+'.json'),body,assets[asset]);assert ready and h==v['actual_hashes'];edition=raw+('/book.pdf' if asset==0 else '/scandata.xml');io.local(edition).open('xb').write(body);assert io.sha(edition)==h['SHA256']
  value=dict(**v,byte_edition=edition,producer_hashes=h);io.write(out+f'/analysis_{asset:02}.json',dict(utc=io.now(),value=value));analyses.append(value)
  if not ready:reason='SOURCE_ASSET_NOT_READY';break
  reason='TWO_DECLARED_ASSETS_CHECKED'
 elapsed=clock()-begin;complete=not failed and (len(analyses)==2 or len(analyses)==1 and not analyses[0]['ready']) and elapsed<=300
 io.write(out+'/summary.json',dict(utc=io.now(),seconds=elapsed,required_stages_complete=complete,stop_reason=reason,analyses=analyses,assets_started=started,owned_children_started=len(children),all_owned_children_ended=all(c['child_ended'] for c in children),retries_substitutions_parsing_text_pixels_model_native=0));print(json.dumps(dict(local_stages_complete=complete,assets_checked=len(analyses),stop_reason=reason)));return complete
if __name__=='__main__':io.verify();pipeline(io.BASE+'/run',io.RAW)
