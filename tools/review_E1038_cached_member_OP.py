from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.lookup_source_history import drive
a=read('results/E1037/v1/independent_audit.json');assert a['prediction_pass']is True and a['all_full_member_files_identical']is True
descriptors={}
for role in ['A','B']:
 v=read('results/E1037/v1/run/'+role+'.json');p=v['ledger']['path'];assert sha(p)==v['ledger']['SHA256'];rows=json.loads((R/p).read_bytes())['records'];matches=[r['source_index']for r in rows if r['source_metadata']['name'].rsplit('/',1)[-1]=='ujipenchars2.txt'];assert len(matches)==1;d=[f for f in v['files']if f['source_index']==matches[0]];assert len(d)==1;descriptors[role]=d[0]
assert descriptors['A']['SHA256']==descriptors['B']['SHA256'] and descriptors['A']['bytes']==descriptors['B']['bytes']
h=descriptors['A']['SHA256'];drive('data/metadata/OP006_source_history_index.json',dict(url=None,sha256=h,PDF_pages=None),'data/metadata/E1038_cached_member_history.json')
write('data/metadata/E1038_cached_member_review.json',dict(utc=now(),members=descriptors,identity_from_completed_opaque_integrity=True,new_member_body_reads=0,new_human_source_views=0,history='data/metadata/E1038_cached_member_history.json',manual_review='Completed E1034/35/36/37 entries and E1036 attribution correction reviewed. Both source member copies opaque-integrity checked, no text/record/coordinate interpretation or sample role admission. Index miss never proves first use, independence or pristine data; pretraining/unindexed exposure unknown.',provider_test_semantic_permission='CLOSED',E1034_contact_definition=False,E1032_body_still_ABSENT=True))
print('E1038 cached data-member identity/history reviewed from sealed metadata only; no payload read/view.')
