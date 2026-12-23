from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E641_preregistration.json')['bindings']);source=Path('src/statistics/sparse_expansion_tables.py');target=source.with_name('sparse_expansion_refutation_tables.py');assert not target.exists();old='from src.statistics.finite_support_table_bitset_decision import decide_tables';new='from src.statistics.finite_support_table_refutation_decision import decide_tables';s=source.read_text(encoding='utf8');assert s.count(old)==1;target.write_text(s.replace(old,new),encoding='utf8');dump(Path('data/metadata/E641_adapter_derivation_receipt.json'),dict(source=source.as_posix(),source_sha256=sha(source),target=target.as_posix(),target_sha256=sha(target),only_import_replacement=[old,new],predicate_budgets_branch_order_and_projection_unchanged=True));print(dict(derived=target.as_posix()))
