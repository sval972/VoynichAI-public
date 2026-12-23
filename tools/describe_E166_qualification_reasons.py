from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E166/v1');p=O/'qualification_reason_counts.json';assert not p.exists();rows=[]
for source in ('cal01','cal02'):
 C=load(O/source/'line_contract.json');E=Counter(k for z in C for k in z['eligibility']['reasons']);R=Counter(k for z in C for k in z['reasons']);rows.append(dict(source=source,source_lines=len(C),eligibility_failures=dict(sorted(E.items())),all_preserved_exclusion_or_geometry_reasons=dict(sorted(R.items())),counts_overlap_per_line=True,CONTENT_strings_not_examined_for_this_summary=True))
dump(p,rows);print(rows)
