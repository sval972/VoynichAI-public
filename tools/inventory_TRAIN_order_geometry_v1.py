from pathlib import Path
import gzip,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
p=Path('results/E180/v1/ZL_strict-v1/token_predictions.jsonl.gz')
with gzip.open(p,'rt',encoding='utf-8') as f:r=json.loads(next(f))
record={'scope':'existing sealed TRAIN archive, fields-only source inspection for prospective ordering design','archive':p.as_posix(),'sha256':sha(p),'fields':sorted(r),'example_geometry':{k:v for k,v in r.items() if k in ('folio_group','page','fold','locus','token_index','length','line','position','is_first','is_last')},'token_content_not_recorded':True,'no_new_aggregate_order_statistic':True}
dump(Path('logs/research_continuation_to_5pct/TRAIN_archive_geometry_inventory_v1.json'),record);print(record)
