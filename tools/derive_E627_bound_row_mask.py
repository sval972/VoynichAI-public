from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('src/statistics/finite_support_table_decision.py');new=Path('src/statistics/finite_support_table_bitset_decision.py');assert not new.exists()
t=old.read_text(encoding='utf8');needle='''                satisfied=None;bits=m
                while bits:
                    flag=bits&-bits;i=flag.bit_length()-1;bits-=flag
                    if not row_units[g][i]&~assigned:satisfied=i;break''';assert t.count(needle)==1
replacement='''                complete=_fully_bound_rows(m,unit_any[g],assigned,upos)
                satisfied=(complete&-complete).bit_length()-1 if complete else None'''
t=t.replace(needle,replacement);needle='class _Censor(Exception):pass';assert t.count(needle)==1
t=t.replace(needle,'''def _fully_bound_rows(compatible,unit_any,assigned,upos):
    missing=0
    for u,rows in unit_any.items():
        if not assigned&(1<<upos[u]):missing|=rows
    return compatible&~missing

'''+needle);new.write_text(t,encoding='utf8');p=Path('data/metadata/E627_source_derivation.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),source=old.as_posix(),source_sha256=sha(old),derived=new.as_posix(),derived_sha256=sha(new),only_semantic_edit='Find identical first fully bound compatible row by complement of union of missing-unit incidence masks',ordering_validation_caps_search_logic_unchanged=True));print(dict(status='DERIVED_NEW_IMMUTABLE_OPTIMIZATION'))
