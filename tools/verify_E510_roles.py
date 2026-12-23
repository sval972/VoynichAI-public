from pathlib import Path
from collections import defaultdict,deque,Counter
import sys,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E510_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E510_output_binding_v1.json')['bindings']);s=load('results/E509/v1/selection.json');rows=load('results/E510/v1/document_role_ledger.json');entries=s['files'];graph=defaultdict(set);pairs=[]
for i,a in enumerate(entries):
 for j,b in enumerate(entries[i+1:],i+1):
  if len(a['name'])>=6 and len(b['name'])>=6 and (a['name'][:len(b['name'])]==b['name'] or b['name'][:len(a['name'])]==a['name']):graph[i].add(j);graph[j].add(i);pairs.append([a['path'],b['path']])
seen=set();groups=0
for i in range(len(entries)):
 if i in seen:continue
 q=deque([i]);seen.add(i);component=[]
 while q:
  n=q.popleft();component.append(n)
  for neighbor in graph[n]:
   if neighbor not in seen:seen.add(neighbor);q.append(neighbor)
 paths=sorted(entries[n]['path'] for n in component);digest=hashlib.sha256(('DCS_CONTEXT_ROLE_V1'+'\x00'+'\x00'.join(paths)).encode('utf8')).hexdigest();bucket=int(digest[:16],16)%100;role='PRIOR_TRAIN' if bucket<70 else 'PRIOR_VAL' if bucket<85 else 'PRIOR_FINAL'
 for n in component:assert rows['rows'][n]==dict(**entries[n],commit=s['commit'],source_identity=s['commit']+':'+entries[n]['path']+':'+entries[n]['sha'],role=role,group_id=digest,bucket=bucket,group_paths=paths,text_family_independence='UNKNOWN',values_exposed=False)
 groups+=1
assert rows['groups']==groups and rows['prefix_role_coupling_pairs']==pairs;selected=sorted([r for r in rows['rows'] if r['role']=='PRIOR_TRAIN'],key=lambda r:r['path'])[:8];assert selected==load('results/E510/v1/first_train_schema_folders.json')
dump(Path('results/E510/v1/independent_BFS_role_audit.json'),dict(status='pass',directories=271,groups=groups,prefix_pairs=len(pairs),roles=dict(Counter(r['role'] for r in rows['rows'])),selected_train_folders=8,production_allocator_not_imported=True,no_corpus_body_reads=True))
