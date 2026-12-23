from pathlib import Path
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.E182_allocation_helpers import VIEWS,read_slots
from src.statistics.literal_pair_allocation import checked_rows
folds=load('data/metadata/E005_development_folds.json')['folds'];split=load('data/metadata/folio_split.json');out={}
for view in VIEWS:
 p=Path(f'results/E180/v1/{view}/token_predictions.jsonl.gz');raw,_=read_slots(p,folds,split);rows=checked_rows(raw);canonical=[{**r,'folio_group':z['folio_group'],'fold':z['fold']} for r,z in zip(rows,raw)];digest=hashlib.sha256(json.dumps(canonical,ensure_ascii=False,separators=(',',':')).encode()).hexdigest();out[view]=dict(archive=p.as_posix(),archive_sha256=sha(p),canonical_sha256=digest,slots=len(rows),lines=len({r['locus_id'] for r in rows}),pages=len({r['page'] for r in rows}),word_or_pair_statistics_computed=False)
record=dict(scope='existing sealed TRAINgeometry/orderedcanonicalhash preflight only, no recurrence stats',views=out,unique_ordered_geometry_hashes=len({v['canonical_sha256'] for v in out.values()}),expected_family_contrasts=3*len({v['canonical_sha256'] for v in out.values()}));p=Path('logs/research_continuation_to_5pct/E188_geometry_preflight_v1.json');assert not p.exists();dump(p,record);print(record)
