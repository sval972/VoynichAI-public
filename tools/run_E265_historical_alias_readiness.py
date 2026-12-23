from pathlib import Path
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.historical_alias_readiness import assess
o=Path('results/E265/v1');reg=load('data/metadata/E265_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();rows=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');out=assess(rows)
assert (out['original_records'],out['accepted_records'],out['marked_spans'],out['unique_signs'],out['unique_sign_expansion_pairs'],out['ambiguous_signs'])==(63226,59158,21615,31,210,16)
decisions=out.pop('record_decisions');families=out.pop('families');pairs=out.pop('pairs');savegz(o/'record_decisions.jsonl.gz',decisions);dump(o/'families.json',families);dump(o/'pairs.json',pairs)
selected_ids={r['record_id'] for r in decisions if r['eligible']};savegz(o/'eligible_original_records.jsonl.gz',[r for r in rows if r['record_id'] in selected_ids]);out['eligible_families']=sum(r['eligible'] for r in families);out['qualifying_pairs']=sum(r['eligible'] for r in pairs);dump(o/'summary.json',out);dump(o/'execution.json',dict(seconds=time.perf_counter()-begin,source_unchanged=True,no_model_fit=True));print(out)
