from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/verify_E618_table_solver.py');new=Path('tools/verify_E627_bound_row_bitset.py');assert not new.exists();t=old.read_text(encoding='utf8')
replacements={"['preregistration','input_freeze','output_freeze']":"['preregistration','output_freeze']","data/metadata/E618_":"data/metadata/E627_","check_guard('E618_SOURCE_FREE_TABLE_DECISIONS')":"check_guard('E627_BOUND_ROW_BITSET_QUALIFICATION')","out=Path('results/E618/v1')":"out=Path('results/E627/v1')","cases=read(out/'cases.jsonl.gz')":"cases=read('results/E618/v1/cases.jsonl.gz')","read(out/'large_truth_AUDIT_ONLY.jsonl.gz')":"read('results/E618/v1/large_truth_AUDIT_ONLY.jsonl.gz')","'Ran 14 tests'":"'Ran 19 tests'","fixtures=14":"fixtures=19"}
for a,b in replacements.items():assert a in t,a;t=t.replace(a,b)
new.write_text(t,encoding='utf8');p=Path('data/metadata/E627_audit_derivation.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),source=old.as_posix(),source_sha256=sha(old),derived=new.as_posix(),derived_sha256=sha(new),literal_replacements=replacements,independent_oracle_logic_unchanged=True))
