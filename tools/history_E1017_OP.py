from pathlib import Path
import sys
from collections import defaultdict
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
new=read('results/E1016/v1/run/A.json')['member_files'];old=read('results/E1010/v1/run/A.json')['member_files'];assert len(new)==104 and len(old)==16
newmap=defaultdict(list);oldmap=defaultdict(list)
for e in new:newmap[e['SHA256']].append([e['ordinal'],e['slot']])
for e in old:oldmap[e['SHA256']].append([e['ordinal'],e['slot']])
archives=['ad41ab679c8b5d90b271ef46be6987cc81211774a695c29dcc5367b2b26ee640','c1e445d158fd74b6adf81f1387ebe051f5a23923bdb0c16f539d6e707ce056d4'];root=R/'data/metadata/E1017_history_objects';root.mkdir(exist_ok=False);entries=[]
for h in sorted(set(newmap)|set(archives)):
 output='data/metadata/E1017_history_objects/'+h+'.json';r=drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),output);entries.append(dict(SHA256=h,history=output,history_SHA256=sha(output),status=r['status'],new_member_ids=newmap.get(h,[]),known_old_pilot_member_ids=oldmap.get(h,[])))
write('data/metadata/E1017_source_history_and_alias_review.json',dict(utc=now(),source_member_files=104,unique_member_SHA256=len(newmap),history_queries=len(entries),entries=entries,within_new_byte_aliases=[dict(SHA256=h,member_ids=ids) for h,ids in newmap.items() if len(ids)>1],known_old_pilot_byte_aliases=[dict(SHA256=h,new_ids=ids,old_pilot_ids=oldmap[h]) for h,ids in newmap.items() if h in oldmap],manual_review='E1007archive/E1008metadata/E1009old8/E1010old16/E1011–E1013old8format/geometric exposures; E1014code-name route CLOSED; E1015new52roles/default CLOSED; E1016all104binary integrity only. No new52pixel/numeric/human interpretation yet. All DEVELOPMENT/quarantined/native membership NOT_VERIFIED; file/byte uniqueness never proves pristine data, writer or source independence.',bounded_index_misses_not_absence_or_first_use=True,no_cohort_or_forecast_changes=True,new_pixel_or_numeric_interpretations=0))
print('E1017 full known-object source histories/metadata-only alias review retained; no pixel or numeric interpretation.')
