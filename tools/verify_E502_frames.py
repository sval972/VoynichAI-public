from pathlib import Path
from itertools import combinations
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E502_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E502_output_binding_v1.json')['bindings']);o=Path('results/E502/v1');start=time.monotonic();total_rows=total_keys=partitions=0
for view in p['views']:
 for direction in p['directions']:
  c=load(o/(view+'_'+direction+'.json'));r=c['result'];local=set()
  for word in sorted(set(c['vocabulary'])):
   if not 4<=len(word)<=64:continue
   for i,j,k in combinations(range(1,len(word)),3):
    spans=[word[:i],word[i:j],word[j:k],word[k:]]
    if not all(1<=len(v)<=16 for v in spans):continue
    partitions+=1
    if direction=='FORWARD':a,b,again,cvalue=spans
    else:cvalue,a,b,again=spans
    if a==again and len({a,b,cvalue})==3:local.add((word,a,b,cvalue))
  assert r['status']=='COMPLETE';assert local=={(z['word'],z['a'],z['b'],z['c']) for z in r['local_rows']}
  expected=set()
  for w,a,b,cvalue in local:
   for w2,a2,d,c2 in local:
    if a==a2 and cvalue==c2 and b!=d:expected.add((a,b,d,cvalue,w,w2))
  actual={(z['key'][0][1],z['key'][1][1],z['key'][2][1],z['key'][3][1],*z['words']) for z in r['solutions']};assert actual==expected
  total_rows+=len(local);total_keys+=len(actual);print(dict(view=view,direction=direction,local_rows=len(local),keys=len(actual)),flush=True)
dump(o/'independent_partition_audit.json',dict(status='pass',cases=8,partitions_examined=partitions,local_rows_checked=total_rows,keys_checked=total_keys,production_enumerator_not_imported=True,body_seconds=time.monotonic()-start))
