from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E162/v2');counts=load(O/'sample_counts.json');coverage={}
for g in ('fit01','fit02','fit03','fit04'):
 values=[v for k,v in counts.items() if k.startswith(g+':')];coverage[g]=dict(min_real_exposures_per_row=min(values),max_real_exposures_per_row=max(values),total_draws=sum(values),unique_rows=len(values))
dump(O/'sampling_coverage.json',dict(status='postfit training-only descriptive cumulative coverage',coverage=coverage));print(coverage)
