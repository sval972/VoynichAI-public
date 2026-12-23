from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E891_io as io
s=(R/'tools/audit_E886.py').read_text(encoding='utf8').replace('E886','E891');s=s.replace('retained_JSON_not_wire_octets=True','retained_selected_E890_metadata_only=True');ast.parse(s);io.local('tools/audit_E891.py').open('x',encoding='utf8').write(s)
print('E891 independent final adapter prepared before freeze')
