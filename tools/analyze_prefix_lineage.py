"""E067 primary immediate-call lineage summaries, no counterfactual claims."""
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,prior_checks
from src.statistics.prefix_lineage import parse
out=ROOT/'results/E067/v2';assert not (out/'analysis.json').exists();manifest=load(out/'manifest.json');assert manifest['status']=='run_complete';prior=prior_checks();old={r['seed']:r for r in load('results/E028/v1/manifest.json')['runs']};summaries=[]
for seed in (19,55):
 lines,details,s=parse((out/f'traced{seed}/trace.tsv').read_text(encoding='utf-8'));assert len(lines)==1199 and s['bins']==old[seed]['bins'] and s['special_proposals']==old[seed]['special_q_proposals'];assert '\n'.join(l['text'] for l in lines)+'\n'==(out/f'traced{seed}/generated_only.txt').read_text(encoding='utf-8');savegz(out/f'special_proposals_{seed}.jsonl.gz',details);dump(out/f'lines_{seed}.json',lines);summaries.append(dict(seed=seed,**s));print(dict(seed=seed,**{k:v for k,v in s.items() if k!='bins'}),flush=True)
dump(out/'analysis.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),analyzer_sha256=sha('tools/analyze_prefix_lineage.py'),parser_sha256=sha('src/statistics/prefix_lineage.py'),prior_unique_hash_checks=len(prior),seeds=summaries,main_holdout_used=False))
