from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/LR024/v1');v=load(O/'validation.json');m=load('data/metadata/LR024_retention_manifest.json')
assert v['status']=='pass' and v['ordered_return_checks']==4 and v['query_checks']==4 and v['retrieval_checks']==6
guard=check_guard('LR024_finite_state_retention_v1')
for p,h in m['hashes'].items():assert sha(p)==h
report='reports/LR024_FINITE_STATE_EVIDENCE_METHODS_REVIEW.md'
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),closed_guard_seconds=guard['seconds'],plain_language_complete=True,budget_closed=True,no_method_qualification_or_novelty_claim=True))
paths=[p.as_posix() for p in Path('literature/raw/LR024').glob('*.json')]+[p.as_posix() for p in Path('literature/notes').glob('LR024*')]
n=seal('LR024',report,'Bounded finite-state primary-method review retained and verified:4queries/6retrievals/4ordered returns; probability summation versus best path and distinct-string search documented. Full papers/figures/library replication incomplete, no novel generic algorithm or native reading claimed. E294 unchanged; open-source proposal remains unqualified.',paths,'Bounded primary-method documentary context, no solver replication, corpus experiment or native language/key adoption')
print(dict(status='sealed',paths=n))
