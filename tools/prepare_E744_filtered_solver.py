from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('src/statistics/unknown_key_junction.py');t=source.read_text(encoding='utf8')
changes=[('class UnknownKeyJunction:','class PrunedKeyJunction:'),('seconds_cap=600,checkpoint=None):','seconds_cap=600,checkpoint=None,domains=None,allowed_records=None):'),("start=time.perf_counter();states=[];","if domains is not None:\n            domains=[set(d) for d in domains]\n            if len(domains)!=visible or any(type(v) is not int or not 0<=v<len(self.alphabet) for d in domains for v in d):raise ValueError('Invalid filter domains')\n        start=time.perf_counter();states=[];"),("if key is None:continue\n                    end=", "if key is None:continue\n                    if domains is not None and any(v>=0 and v not in domains[c] for c,v in enumerate(key)):continue\n                    if allowed_records is not None and idx not in allowed_records.get((pos,prefix),set()):continue\n                    end=")]
for old,new in changes:assert t.count(old)==1;t=t.replace(old,new)
p=Path('src/statistics/pruned_key_junction.py');assert not p.exists();p.write_text(t,encoding='utf8')
q=Path('data/metadata/E744_solver_copy_receipt.json');assert not q.exists();dump(q,dict(utc=datetime.now(timezone.utc).isoformat(),before_qualification=True,source=source.as_posix(),source_sha256=sha(source),derived=p.as_posix(),derived_sha256=sha(p),replacements=[dict(old=a,new=b) for a,b in changes],original_unchanged=True,traversal_and_original_caps_unchanged=True))
