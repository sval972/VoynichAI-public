from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('src/statistics/fixed_length_support.py');dest=Path('src/statistics/fixed_length_refutation_support.py');assert not dest.exists()
t=source.read_text(encoding='utf8');old='from src.statistics.finite_support_table_bitset_decision import decide_tables';new='from src.statistics.finite_support_table_refutation_decision import decide_tables';assert t.count(old)==1
header='# E646 immutable E643 derivative: only decision import changed to traced E640.\n'
dest.write_text(header+t.replace(old,new),encoding='utf8')
dump(Path('data/metadata/E646_profile_trace_derivation.json'),dict(source=source.as_posix(),source_sha256=sha(source),destination=dest.as_posix(),destination_sha256=sha(dest),only_edit=dict(before=old,after=new),header=header,original_unchanged=True))
