from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
archive=io.local(io.BASE+'/prebuild/metadata_only_templates');archive.mkdir(parents=True,exist_ok=False);old={}
for name,target in [('E1005_worker.py','E1005_tree_worker'),('E1005_driver.py','E1005_tree_driver')]:
 p=R/'tools'/name;raw=p.read_bytes();(archive/name).open('xb').write(raw);old['tools/'+name]=io.sha('tools/'+name);source='"""E1005 full-ledger scientific entry point; initial template retained in prebuild."""\nfrom pathlib import Path\nimport sys\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))\nfrom tools.'+target+' import main\nif __name__==\'__main__\':main()\n';ast.parse(source);p.write_bytes(source.encode())
io.write('data/metadata/E1005_ledger_adapter_preparation.json',dict(utc=io.now(),before_actual_source=True,metadata_only_unexecuted_template_bindings=old,templates_preserved_not_scientific_results=True,actual_full_ledger_driver='tools/E1005_tree_driver.py',actual_full_ledger_worker='tools/E1005_tree_worker.py',compatibility_entries_only_delegate_to_full_ledger_code=True));print('E1005 unused metadata templates retained; scientific entries now delegate to full-ledger implementations.')
