from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
for action,fn in [('freeze','freeze'),('launch','launch'),('final','actual')]:io.local('tools/run_E1087_'+action+'_OP.py').open('x',encoding='utf8',newline='\n').write("from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1087_lifecycle import "+fn+'\n'+fn+'()\n')
print('E1087 prospective owned-only lifecycle entrypoints prepared; zero source APIs.')
