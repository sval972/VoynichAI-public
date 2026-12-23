from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
root=R/'data/metadata/E1018_history_objects';root.mkdir(exist_ok=False)
objects={}
for role in ['A','B']:
 v=read('results/E1017/v1/run/'+role+'.json')
 for name in ['documents','pixels']:
  e=v['ledgers'][name];objects.setdefault(sha(e['path']),[]).append(e['path'])
 for row in v['private_images']:
  e=row['plane'];assert sha(e['path'])==e['SHA256'];objects.setdefault(e['SHA256'],[]).append(e['path'])
entries=[]
for h,paths in sorted(objects.items()):
 out='data/metadata/E1018_history_objects/'+h+'.json';v=drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),out)
 entries.append(dict(SHA256=h,paths=paths,history=out,history_SHA256=sha(out),status=v['status']))
write('data/metadata/E1018_source_history_review.json',dict(utc=now(),entries=entries,manual_review='E1015 fixed52 DEVELOPMENT selection; E1016 opaque member intake; E1017 full grammar/pixel exposure and unsupported zero_axis; complete format ledgers agree, scores/groups None and absent. All52 retained separate A/B witnesses reused. E1014 literal code lead CLOSED. No new source view, retrieval, code lead, subset or score permission. Old8 pilot E1013 geometric compatibility does not establish domain validity of52. E1002 README tail and native/validation/test remain CLOSED.',bounded_misses_not_first_use_or_independence=True,native_membership='NOT_VERIFIED',new_domain_measurements=0))
print('E1018 cached-object history metadata recorded; no new domain measurements.')
