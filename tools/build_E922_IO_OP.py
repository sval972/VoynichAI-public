from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,read
assert read('data/metadata/E922_preregistration.json')['before_implementation_or_selection']
s=local('tools/E918_io.py').read_text(encoding='utf8').replace('E918','E922');ast.parse(s)
with local('tools/E922_io.py').open('xb')as f:f.write(s.encode('utf8'))
print('E922strictIO adapter created; no target semantic selection.')
