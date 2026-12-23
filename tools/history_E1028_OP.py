from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
root=R/'data/metadata/E1028_history_objects';root.mkdir(exist_ok=False);old=read('data/metadata/E1018_source_history_review.json');entries=[]
for e in old['entries']:
 h=e['SHA256'];assert all(sha(p)==h for p in e['paths']);out='data/metadata/E1028_history_objects/'+h+'.json';v=drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),out)
 entries.append(dict(SHA256=h,paths=e['paths'],history=out,history_SHA256=sha(out),status=v['status']))
write('data/metadata/E1028_source_history_review.json',dict(utc=now(),entries=entries,prior_history_SHA256=sha('data/metadata/E1018_source_history_review.json'),manual_review='Read E1017 protocol and worker/model/audit, E1018 full domain report/data/input roles and E1019/E1027 exact model-domain/continuity results. Reuse same52 DEVELOPMENT cases and separate original parse/sample witnesses; new centered max-extent source-to-full-square-canvas model, not old per-axis/bbox model or E1017 repair. No original source/README tail/provider evaluation/native holdout or human coordinate/image views. Old forecasts stay None/eight score paths absent. This metadata history step performs no scores; proposed scoring awaits registration/release. Full source-file disjointness is not writer/provider independence or pristine data.',bounded_misses_not_first_use_or_independence=True,native_membership='NOT_VERIFIED',new_model_scores=0))
print('E1028 cached-object history and bounded manual scope review recorded; zero scores or source views.')
