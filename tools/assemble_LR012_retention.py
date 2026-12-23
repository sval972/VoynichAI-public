from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
for name,length in [('LR012_search1',32787),('LR012_access2',33467),('LR012_access3',644)]:
 chunks=sorted(Path('data/metadata').glob(name+'_chunk*.json'));s=''.join(json.loads(p.read_text(encoding='utf-8-sig')) for p in chunks);assert len(s)==length
 out=Path('data/metadata')/(name+'.json');assert not out.exists();dump(out,s)
 print(name,len(s))
 for term in ['Orchestrator','Observer','Borg','Brougham','Maximilian','stochastic','random seeds','permission','2693460','PyQt','SQLite','Vigen','Internal Error','Cache miss']:
  start=0;count=0
  while count<2:
   i=s.lower().find(term.lower(),start)
   if i<0:break
   print(term,s[max(0,i-120):i+750]);start=i+len(term);count+=1