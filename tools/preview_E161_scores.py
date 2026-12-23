from pathlib import Path
from collections import defaultdict
import json
p=Path('results/E161/v1/final_outputs.jsonl');rows=[json.loads(z) for z in p.read_text().splitlines()];g=defaultdict(list)
for z in rows:g[(z['arm'],z['mode'],z['role'])].append(z)
for key,v in g.items():
 if key[0]=='paired_white' and key[1]=='greedy':
  N=sum(z['target_length'] for z in v);E=sum(z['edit_errors'] for z in v);print(key,'PROVISIONAL completed_lines',len(v),'CER',E/N if N else None,'nonempty',sum(z['decoded_length']>0 for z in v))
print('Outputs',len(rows),'of1248; final summary not yet available')
