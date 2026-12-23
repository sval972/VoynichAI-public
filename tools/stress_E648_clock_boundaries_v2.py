"""Supplemental source-free resource-boundary stress before larger control search."""
from pathlib import Path
import sys,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
from src.statistics.proof_guided_length_search_v2 import search_length_profiles
out=Path('results/E648/v1/CLOCK_STRESS_V2');out.mkdir(exist_ok=False);start=time.monotonic();errors=[];counts=collections.Counter()
budgets=[2e-5,4e-5,8e-5,1e-4,2e-4,5e-4,1e-3]
for i in range(1400):
    b=budgets[i%len(budgets)]
    try:
        r=search_length_profiles([0,1],list('ab'),[[[[0,'a']]],[[[1,'b']]]],max_seconds=b);assert r['status'] in ['POSSIBLE','UNKNOWN_CENSORED'];counts[r['status']]+=1
    except Exception as e:errors.append(dict(index=i,budget=b,error_type=type(e).__name__,message=str(e)))
dump(out/'summary.json',dict(status='PASS' if not errors else 'FAIL',trials=1400,counts=dict(counts),errors=errors,budgets=budgets,source_sha256=sha('src/statistics/proof_guided_length_search_v2.py'),before_larger_control_search=True,source_free_supplement_not_native_experiment=True,seconds=time.monotonic()-start));print(dict(trials=1400,errors=len(errors),counts=dict(counts)))
