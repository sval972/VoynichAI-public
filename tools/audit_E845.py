from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E845_io as io,E845_reference as q
from tools.E845_verify import check_run
from tools.E845_review_verify import check
io.verify();reg=io.parameters('data/metadata/E845_preregistration.json');freeze=io.read('data/metadata/E845_code_freeze.json');bindings={**io.read('data/metadata/E845_preregistration.json')['bindings'],**freeze['bindings']}
tags=['E845_registration_v1','E845_qualification_v1','E845_freeze_v1','E845_pipeline_v1','OP_E845_show_v1','OP_E845_receipt_v1']
if io.local(io.BASE+'/reading/annotations.json').exists():tags.append('OP_E845_annotation_v1')
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
s=io.read(io.BASE+'/run/start.json');e=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E845_pipeline_v1_guard.json');assert freeze['utc']<s['utc'] and g['started_utc']<=s['utc']<=e['utc']<=g['finished_utc'] and g['worker_pid']==s['parent_pid']
v=check_run('data/metadata/E845_preregistration.json',io.BASE+'/run');p2='PARTIAL_OR_UNKNOWN';reconstructed=0
if v['P0']=='PASS_SCOPED_PROVENANCE' and v['P1']=='SOURCE_BOUND_CONTEXTS_ONLY':
 rows=q.actual(reg);assert rows==v['rows'][1];reconstructed=len(rows);i=io.read(io.BASE+'/reading/intent.json');assert i['contexts']==4 and i['display_sha256']==io.sha(io.BASE+'/run/display.txt') and i['scalars']==len(io.local(io.BASE+'/run/display.txt').read_bytes().decode('utf8'))<=reg['max_display_scalars'];p2=check(io.BASE+'/reading',rows)
for folder in ['run','reading']:
 for p in io.local(io.BASE+'/'+folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
for p in ['data/metadata/E845_receipt_input.json','data/metadata/E845_annotation_input.json']:
 if io.local(p).exists():bindings[p]=io.sha(p)
out=dict(utc=io.now(),P0=v['P0'],P1=v['P1'],P2=p2,P3='NO_NATIVE_LANGUAGE_OR_MECHANISM_INFERENCE',independently_reconstructed_contexts=reconstructed,checked_bindings=len(bindings),bindings=bindings,semantic_observers=1,semantic_classifications_not_independently_verified=True,all_owned_children_ended=True,external_review=False)
io.write(io.BASE+'/independent_audit.json',out);print(json.dumps({k:out[k] for k in ['P0','P1','P2','checked_bindings']}))
