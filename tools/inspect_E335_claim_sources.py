from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
for eid in ('E324','E325','E326','E327','E328','E329','E330','E331','E332','E333','E334','E336','E337','E338','E339','LR027','LR028'):
 root=Path('results')/eid
 print(eid)
 for name in ('v1/summary.json','v1/producer_summary.json','v1/validation.json','validation.json','retention_validation.json','review_validation.json'):
  p=root/name
  if p.exists():
   o=load(p);print(name,{k:v for k,v in o.items() if not isinstance(v,(dict,list))})
