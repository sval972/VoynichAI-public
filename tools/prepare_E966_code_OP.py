from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E966_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for p in(R/'tools').glob('*E966*.py'):ast.parse(p.read_bytes().decode())
for p in ['run','independent_audit.json','raw']:assert not io.local(io.BASE+'/'+p).exists()
io.write('data/metadata/E966_code_preparation.json',dict(utc=io.now(),new_independent_regex_and_manual_token_scanners=True,strict_original_metadata_schema_and_source_order=True,new_label_predicate_not_run_on_actual_inventory=True,no_new_request_pixel_or_corpus=True));print('E966 code prepared before actual metadata predicate, no payload I/O.')
