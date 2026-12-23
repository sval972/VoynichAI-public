from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local
for name,fun in [('freeze','freeze'),('launch','launch'),('actual','actual'),('prepare_reading','prepare'),('record_reading','record')]:local('tools/OP013_'+name+'_OP.py').open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.OP013_lifecycle import "+fun+'\n'+fun+'()\n')
print('OP013 guarded entry points prepared; no actual source copy or reviewer.')
