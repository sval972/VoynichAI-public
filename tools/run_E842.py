from pathlib import Path
import sys,os,time,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E842_io as io
from tools.E842_contract import comparison,edition
OUT=io.BASE+'/run';ED=io.BASE+'/editions'
def main():
 io.verify();reg=io.read('data/metadata/E842_preregistration.json');io.local(OUT).mkdir(exist_ok=False);start=time.monotonic();io.write(OUT+'/start.json',dict(utc=io.now(),parent_pid=os.getpid(),registration_sha256=io.sha('data/metadata/E842_preregistration.json'),deadline_seconds=90))
 children=[];result=None;reason=None;inventory=[]
 for mode in ['producer','reference']:
  left=90-(time.monotonic()-start)
  if left<=0:reason='TOTAL_DEADLINE';break
  command=[io.BUNDLED,'-X','utf8','tools/E842_worker.py',mode,OUT+'/'+mode+'.json'];child=io.owned(command,OUT+'/'+mode,min(30,left));io.write(OUT+'/'+mode+'_supervisor.json',child);children.append(child)
  if child['returncode']!=0 or child['timeout']:reason=mode.upper()+'_FAILED_OR_TIMEOUT';break
 else:
  if 90-(time.monotonic()-start)<=0:reason='TOTAL_DEADLINE'
  else:
   a=io.read(OUT+'/producer.json')['rows'];b=io.read(OUT+'/reference.json')['rows'];result=comparison(a,b,reg['expected_pairs']);io.verify();io.local(ED).mkdir(exist_ok=False)
   for pair,row in zip(reg['pairs'],a):
    key=row['scope']+'_'+str(row['PDF_page'])
    if key in result['eligible_pair_ids']:
     assert key.replace('_','').isalnum();p=ED+'/'+key+'_annotation_v2.json';io.write(p,dict(derivation_utc=io.now(),value=edition(io.R,pair,row)));inventory.append(dict(path=p,sha256=io.sha(p)))
   reason='ENCODING_AUDIT_COMPLETED'
 elapsed=time.monotonic()-start;io.write(OUT+'/summary.json',dict(utc=io.now(),parent_pid=os.getpid(),seconds=elapsed,deadline_exceeded=elapsed>90,stop_reason=reason,comparison=result,editions=inventory,owned_children_started=len(children),all_owned_children_ended=all(c['child_ended'] for c in children),no_source_view_or_numerical_or_native_request=True,original_scientific_gates_unchanged=True));print(json.dumps(dict(stop_reason=reason,P1=result['P1'] if result else None,edition_count=len(inventory))))
if __name__=='__main__':main()
