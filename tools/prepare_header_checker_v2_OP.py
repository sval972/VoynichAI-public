from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
s=(R/'tools/check_declared_header_spacing_OP.py').read_bytes().decode();needle="f=read('data/metadata/'+scope+'_code_freeze.json')";assert needle in s
s=s.replace(needle,"f=read('data/metadata/'+scope+('_process_partial.json'if scope=='E978'else'_code_freeze.json'))\nif scope=='E978':assert f['original_code_freeze_ABSENT']and all(not(R/p).exists()for p in f['original_missing_paths'])")
ast.parse(s);(R/'tools/check_declared_header_spacing_OP_v2.py').open('xb').write(s.encode())
print('Additive header checker admits E978 partial-bound owned bytes without fabricating its absent freeze.')
