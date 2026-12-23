from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
from tools.checkpoint_selected_scopes_target1_v37_stream import validate,check
n=dict(original_missing_entity_path='OWNED/body.bin',no_body_backfill_permitted=True,not_a_missing_promised_body_or_P0_partial=True,source_status='OWNED',logical_open_calls=1,entity_read_calls=0,entity_retained_bytes=0)
p=dict(method='HEAD',source_status='OWNED',logical_open_calls=1,entity_read_calls=0,entity_retained_bytes=0);assert validate(n,p,False,'OWNED/body.bin','HEAD')
p.update(method='GET',body_file_created=False,body_EOF=False,body_complete=False,entity_SHA256=None,explicit_observed_body_bytes=0);assert validate(n,p,False,'OWNED/body.bin','GET');checks=2
for target,key,value in [('note','logical_open_calls',True),('packet','entity_read_calls',False),('packet','body_file_created',True),('packet','entity_SHA256','0'*64),('packet','explicit_observed_body_bytes',1),('note','no_body_backfill_permitted',False),('note','original_missing_entity_path','OWNED/other.bin')]:
 a=copy.deepcopy(n);b=copy.deepcopy(p);(a if target=='note'else b)[key]=value
 try:validate(a,b,False,'OWNED/body.bin','GET');raise RuntimeError('bad preservation state accepted')
 except AssertionError:checks+=1
try:validate(n,p,True,'OWNED/body.bin','GET');raise RuntimeError('backfilled body accepted')
except AssertionError:checks+=1
records=check();write('data/metadata/E1032_no_body_checkpoint_qualification.json',dict(utc=now(),status='PASS',owned_checks=checks,actual_metadata_only_checks=records,helper_SHA256=sha('tools/checkpoint_selected_scopes_target1_v37_stream.py'),no_new_experiment_or_source_view=True));print('Immutable no-body checkpoint extension PASS; strict types/absence/hash metadata only, no source body/header view.')
