from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
source='tools/checkpoint_selected_scopes_target1_v9_stream.py';original=(R/source).read_bytes();s=original.decode('utf8')
def change(old,new):
 global s
 assert s.count(old)==1,(old,s.count(old));s=s.replace(old,new,1)
change('in [13,14,15,16]','in [13,14,15,16,17]')
change("scope in ['E870','E872','E884','E899']","scope in ['E870','E872','E884','E899','E917']")
change("'E901':'NOT_READY_TECHNICAL_GATE'","'E901':'NOT_READY_TECHNICAL_GATE','E917':'PARTIAL_FINAL_SERIALIZATION'")
change("  if scope=='E899':", "  if scope=='E917':\n   assert scope not in exceptions;exceptions[scope]=a['P0'];assert a['additional_original_P0_partial']and a['all_owned_children_ended']and a['original_final_not_backfilled_or_rerun'];assert all(not(R/p).exists()for p in a['original_missing_paths'])\n  if scope=='E899':")
change("else 'OP_'+scope+'_final_v1')","else 'OP_E917_closure_v1' if scope=='E917' else 'OP_'+scope+'_final_v1')")
anchor=" if 'E899'in exceptions:"
change(anchor,""" if 'E917'in exceptions:
  saved=read('data/metadata/E917_process_partial.json');assert saved['P0']=='PARTIAL_FINAL_SERIALIZATION'and saved['prediction_pass']is None and saved['all_owned_children_ended']and saved['original_final_not_backfilled_or_rerun'];assert all(not(R/p).exists()for p in saved['original_missing_paths']);assert not(R/'results/E917/v1/independent_audit.json').exists()
  failed=read('logs/storage_resume_2026_10_03/OP_E917_final_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events']and not failed['stop_reason']
"""+anchor)
change('assert partial_count==16 and',"assert partial_count==17 and exceptions['E917']=='PARTIAL_FINAL_SERIALIZATION' and")
change('+E899requestdeadline).','+E899requestdeadline+E917finalserialization).')
ast.parse(s)
dest='tools/checkpoint_selected_scopes_target1_v10_stream.py'
with(R/dest).open('xb')as f:f.write(s.encode('utf8'))
assert(R/source).read_bytes()==original
write('logs/checkpoint_v10_E917_partial_extension.json',dict(utc=now(),source=source,source_SHA256=hashlib.sha256(original).hexdigest(),new_helper=dest,new_helper_SHA256=sha(dest),
 old_helper_unchanged=True,addition='E917originalfinal serialization partial separately preserved;17totalP0partials;E901stillseparate nonpass',
 original_final_not_created=True,no_experiment_rerun_or_source_read=True))
print('Operational checkpoint v10 created: E917partial plus16oldpartials, no audit backfill.')
