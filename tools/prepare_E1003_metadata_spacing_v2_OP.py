from pathlib import Path
import sys, ast
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools import E1003_io as io
archive=io.local(io.BASE+'/prebuild/metadata_spacing_v2')
archive.mkdir(parents=True,exist_ok=False)
before={}
for name in ['E1003_metadata_A.py','E1003_metadata_B.py']:
 path=R/'tools'/name
 raw=path.read_bytes()
 before['tools/'+name]=io.sha('tools/'+name)
 (archive/name).open('xb').write(raw)
 text=raw.decode().replace("else256", "else 256")
 assert text!=raw.decode()
 ast.parse(text)
 path.write_bytes(text.encode())
io.write('data/metadata/E1003_metadata_spacing_v2_preparation.json',dict(utc=io.now(),original_bindings=before,before_actual_source=True,original_AST_failure='Initial direct AST check failed on missing whitespace in conditional else256 before any reader import/source access.',original_AST_tool_return_not_retained_locally=True,broken_original_source_archives_retained=True,current_bindings={p:io.sha(p)for p in before}))
print('E1003 metadata-reader spacing corrected before qualification/source; broken originals retained.')
