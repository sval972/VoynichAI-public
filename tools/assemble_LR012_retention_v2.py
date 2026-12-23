from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load
for name,length in [('LR012_search1',32787),('LR012_access2',33467),('LR012_access3',644)]:
 chunks=sorted(Path('data/metadata').glob(name+'_chunk*.json'));s=''.join(json.loads(p.read_text(encoding='utf-8-sig')) for p in chunks);assert len(s)==length
 out=Path('data/metadata')/(name+'.json')
 if out.exists():assert load(out)==s
 else:dump(out,s)
 print(name,len(s))
 for term in ['Borg','Brougham','Maximilian','random seeds','2693460','SQLite','language','github.com/descrypt','Internal Error','Cache miss']:
  i=s.lower().find(term.lower())
  if i>=0:print(term,s[max(0,i-90):i+950])