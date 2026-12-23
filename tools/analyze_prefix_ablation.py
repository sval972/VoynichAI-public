"""E068 same parser invariants plus frozen trigger and surface endpoints."""
import sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,savegz,prior_checks
from src.statistics.prefix_ablation import parse,surface_table
out=ROOT/'results/E068/v1';assert not (out/'lineage.json').exists();m=load(out/'manifest.json');assert m['status']=='run_complete';prior=prior_checks();results=[];divergences=[];old={r['seed']:r for r in load('results/E067/v2/analysis.json')['seeds']}
for seed in (19,55):
 traces={}
 for variant in ('BASE','NO_SPECIAL'):
  name=f'{variant}_{seed}';text=(out/name/'trace.tsv').read_text(encoding='utf-8');traces[variant]=text.splitlines();lines,details,s=parse(text,variant=='NO_SPECIAL');generated=(out/name/'generated_only.txt').read_text(encoding='utf-8');assert '\n'.join(l['text'] for l in lines)+'\n'==generated and len(lines)==1199
  if variant=='BASE':assert {k:v for k,v in s.items() if k not in ('trigger_opportunities','trigger_prefixes')}=={k:v for k,v in old[seed].items() if k!='seed'}
  else:assert s['special_proposals']==0
  savegz(out/f'lines_{name}.jsonl.gz',lines);savegz(out/f'special_{name}.jsonl.gz',details);surface=surface_table(generated.splitlines());results.append(dict(variant=variant,seed=seed,lineage=s,surface=surface));print(dict(variant=variant,seed=seed,words=s['total_emitted_words'],triggers=s['trigger_opportunities'],trigger_prefixes=s['trigger_prefixes'],surface=surface),flush=True)
 a,b=traces['BASE'],traces['NO_SPECIAL'];first=next(i for i,(x,y) in enumerate(zip(a,b)) if x!=y);left=a[first].split('\t');right=b[first].split('\t');assert left[0]==right[0]=='P' and left[:6]==right[:6] and left[7:11]==right[7:11] and left[11]=='true' and right[11]=='false';aa=(out/f'BASE_{seed}/generated_only.txt').read_text().splitlines();bb=(out/f'NO_SPECIAL_{seed}/generated_only.txt').read_text().splitlines();firstline=next(i for i,(x,y) in enumerate(zip(aa,bb)) if x!=y);divergences.append(dict(seed=seed,first_different_trace_record=first+1,base_event=a[first],no_special_event=b[first],first_different_generated_line=firstline+1,base_line=aa[firstline],no_special_line=bb[firstline]))
dump(out/'lineage.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),analyzer_sha256=sha('tools/analyze_prefix_ablation.py'),parser_sha256=sha('src/statistics/prefix_ablation.py'),prior_unique_hash_checks=len(prior),runs=results,divergences=divergences,main_holdout_used=False))
