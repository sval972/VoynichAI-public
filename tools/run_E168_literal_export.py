from pathlib import Path
from datetime import datetime,timezone
import sys,time,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from src.corpus.alto_markup import extract
from src.corpus.literal_export_inventory import audit
O=Path('results/E168/v1');assert not (O/'summary.json').exists();r=load('data/metadata/E168_preregistration.json');assert sha(r['protocol'])==r['sha256'] and unicodedata.unidata_version==r['unicode_database_version']
for p,h in {**r['inputs'],**r['code']}.items():assert sha(p)==h
started=time.perf_counter();summaries=[];candidates=[]
for s in load('results/E160/v1/acquired_sources.json'):
 g=s['source_id'];assert s['role']=='FIT';raw=Path(s['XML']['path']).read_bytes();assert sha(s['XML']['path'])==s['XML']['sha256'];out=audit(extract(raw),raw);old=load(f'results/E160/v1/{g}/line_contract.json');assert len(out['rows'])==len(old)
 for row,c in zip(out['rows'],old):
  assert row['line_index']==c['index'] and row['line_id']==c['line_id'] and row['eligibility']==c['eligibility'];assert [z['decoded_codepoints'] for z in row['strings']]==[[ord(k) for k in z['content']] for z in c['source_strings']]
  if row['punctuation_spacing_only_candidate']:candidates.append(dict(source=g,line_index=row['line_index'],line_id=row['line_id'],outside_codepoints=row['outside_codepoints'],original_eligible=c['eligibility']['eligible'],original_evaluation_ready=c['evaluation_ready']))
 dump(O/(g+'_inventory.json'),out);summaries.append(dict(source=g,lines=out['lines'],strings=out['strings'],decoded_codepoints=out['decoded_codepoints'],eligible_lines=out['eligible_lines'],candidate_lines=out['candidate_lines'],distinct_outside_codepoints=sum(not z['declared'] for z in out['inventory']),outside_occurrences=len(out['outside_occurrences'])))
assert sum(z['lines'] for z in summaries)==194;dump(O/'source_summaries.json',summaries);dump(O/'candidate_rows.json',candidates);dump(O/'summary.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),full_completed=True,sources=4,lines=194,strings=sum(z['strings'] for z in summaries),decoded_codepoints=sum(z['decoded_codepoints'] for z in summaries),candidate_lines=len(candidates),primary_pass=bool(candidates),unicode_database_version=unicodedata.unidata_version,source_labels_changed=False,source_views_normalized=False,new_pixels_loaded=False,model_updates=0,CAL_source_CONTENT_or_pixels_parsed=False,FINAL_unselected_author_test_native_exposed=False));dump(O/'execution.json',dict(seconds=time.perf_counter()-started,CPU_only=True,artifact_bytes=sum(p.stat().st_size for p in O.rglob('*') if p.is_file())));print(load(O/'summary.json'))
