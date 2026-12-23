from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E998_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
paths=sorted(p.relative_to(R).as_posix()for p in(R/'tools').glob('*E998*.py'))
for p in paths:ast.parse(io.local(p).read_bytes().decode())
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists();io.write('data/metadata/E998_build_check.json',dict(utc=io.now(),code_bindings={p:io.sha(p)for p in paths},existing_inventory_hash_checks_only=True,new_predicate_not_run_on_actual_metadata=True,no_actual_registered_model_or_keys_decoded_yet=True));print('E998 syntax/frozen-source hashes checked; no actual label predicate or payload I/O.')
