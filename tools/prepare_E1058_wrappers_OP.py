from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local
for name,fun in [('freeze','freeze'),('launch','launch'),('actual','actual'),('prepare_reading','prepare'),('record_reading','record')]:local('tools/E1058_'+name+'_OP.py').open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.E1058_lifecycle import "+fun+'\n'+fun+'()\n')
print('E1058 guarded stage entry points prepared; no source analysis.')
