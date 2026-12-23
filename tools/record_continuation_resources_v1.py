from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys,gzip,json,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E182_allocation_helpers import VIEWS,read_slots
O=Path('logs/research_continuation_to_5pct');O.mkdir(exist_ok=True);out=O/'authorization_and_resources_v1.json';assert not out.exists();gpu=subprocess.run(['nvidia-smi','--query-gpu=name,memory.total,driver_version','--format=csv,noheader'],capture_output=True,text=True);estimate={};folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json')
for view in VIEWS:
 rows,slots=read_slots(Path('results/E180/v1')/view/'token_predictions.jsonl.gz',folds,split);estimate[view]={}
 for scope in ('physical_group','development_fold'):
  buckets=defaultdict(list)
  for z in slots:buckets[z['folio_group'] if scope=='physical_group' else z['fold'],len(z['token'])].append(z)
  count=sum(len({z['token'] for z in items})*len({z['page'] for z in items}) for items in buckets.values());estimate[view][scope]=dict(marginal_terms=count,slots=len(slots),groups=len(buckets))
dump(out,dict(created_utc=datetime.now(timezone.utc).isoformat(),user_explicit_instruction='Continue experiments toward decipherment as long as allowance exists; stop around5 percent remaining. CPU/GPU/memory and D free disk authorized.',active_goal_created=True,latest_allowance_used_percent=22,requested_remaining_percent=5,CPU_logical_threads=12,memory_bytes=68549287936,D_free_bytes=214587039744,GPU_inventory_returncode=gpu.returncode,GPU_inventory_stdout=gpu.stdout,GPU_inventory_stderr=gpu.stderr,E185_archive_geometry_estimates=estimate,E185_geometry_only_no_new_scores=True,new_sources_or_closed_corpus_parsed=False));print(dict(gpu=gpu.stdout.strip(),estimates=estimate))
