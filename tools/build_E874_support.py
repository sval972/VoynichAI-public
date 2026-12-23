from pathlib import Path
import sys,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
assert read('data/metadata/E874_preregistration.json')['resolve_call_mechanism_test_required']
planned={};adapters=[]
def add(src,dst,s):
 ast.parse(s,filename=dst);assert not (R/dst).exists();planned[dst]=s;adapters.append(dict(source=src,source_SHA256=sha(src),destination=dst))
for kind in ['producer','reference']:
 src='tools/E872_'+kind+'.py';dst='tools/E874_'+kind+'.py';s=(R/src).read_text(encoding='utf8');start=s.index('def record_path(');end=s.index('def file_identity(',start);s=s[:start]+'from tools.E874_path_'+kind+' import record_path,prepare\n\n'+s[end:]
 needle=' for index,profile in enumerate(profiles):' if kind=='producer' else " for index,profile in enumerate(data['profiles']):";assert s.count(needle)==1;s=s.replace(needle,needle+'\n  profile=prepare(profile)',1);add(src,dst,s)
for name in ['E872_io.py','E872_worker.py','run_E872.py','E872_verify.py','E872_reader.py','qualify_E872_inventory.py','qualify_E872_boundaries.py','qualify_E872_cache_order.py','audit_E872.py','issue_E872_launch_permit.py','run_E872_final.py','prepare_E872_reading_v2.py','record_E872_reading.py']:
 src='tools/'+name;dst='tools/'+name.replace('E872','E874');s=(R/src).read_text(encoding='utf8').replace('E872','E874');add(src,dst,s)
for dst,s in planned.items():(R/dst).open('x',encoding='utf8').write(s)
for a in adapters:a['destination_SHA256']=sha(a['destination'])
write('data/metadata/E874_support_build_manifest.json',dict(utc=now(),adapters=adapters,source_E872_files_unchanged=True,path_helpers_replaced_by_independently_written_ordered_walks=True,profile_context_prepared_once_per_profile=True,before_qualification_and_actual_payload_inventory=True));print(json.dumps(dict(adapters=len(adapters),actual_inventory=False)))
