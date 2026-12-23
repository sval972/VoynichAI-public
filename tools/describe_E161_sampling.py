from pathlib import Path
import json
p=Path('results/E161/v1');x=json.loads((p/'sample_counts.json').read_text());o={}
for g in ['fit01','fit02','fit03','fit04']:
 v=[n for k,n in x.items() if k.startswith(g+':')];o[g]={'min_real_exposures_per_row':min(v),'max_real_exposures_per_row':max(v),'total_draws':sum(v),'unique_rows':len(v)}
(p/'sampling_coverage.json').write_text(json.dumps({'status':'training_only_postfit_descriptive','coverage':o},indent=2)+'\n')
print(o)
