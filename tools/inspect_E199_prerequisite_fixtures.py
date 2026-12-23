from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
for e in ('E193','E194'):
 z=load('data/metadata/'+e+'_preregistration.json');print(e,{k:v for k,v in z.items() if 'fixture' in k or 'test' in k})
