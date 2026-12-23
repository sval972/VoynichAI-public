"""Additive checkpoint support for complete E901 technical nonpass, not partial."""
from pathlib import Path
import sys,hashlib,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/checkpoint_selected_scopes_target1_v8_stream.py'
new='tools/checkpoint_selected_scopes_target1_v9_stream.py'
b=(R/old).read_bytes();s=b.decode('utf8')
needle="'E899':'PARTIAL_REQUEST_DEADLINE_MISSING_ACQUISITION_RECEIPT'}.get(scope,'PASS_SCOPED_PROVENANCE')"
assert s.count(needle)==1
s=s.replace(needle,"'E899':'PARTIAL_REQUEST_DEADLINE_MISSING_ACQUISITION_RECEIPT','E901':'NOT_READY_TECHNICAL_GATE'}.get(scope,'PASS_SCOPED_PROVENANCE')",1)
needle=" if 'E899'in exceptions:\n"
assert s.count(needle)==1
addition=''' if 'E901' in {x['scope'] for x in older+new}:
  saved=read('results/E901/v1/independent_audit.json');assert saved['P0']=='NOT_READY_TECHNICAL_GATE' and saved['P1']=='NOT_READY' and saved['prediction_pass']is False and saved['facts']is None and saved['all_owned_children_ended'];assert saved['gates']['no_denials']is False and all(v for k,v in saved['gates'].items()if k!='no_denials')
  add=read('data/metadata/E901_technical_stop_addendum.json');assert add['original_final_SHA256']==sha('results/E901/v1/independent_audit.json')and add['additional_original_P0_partial']is False and not add['missing_actor_receipts'];assert not(R/add['original_positive_report_absent']).exists();assert all((R/('results/E901/v1/run/'+r+'.json')).is_file()for r in ['producer','reference']);assert 'E901'not in exceptions
'''
s=s.replace(needle,addition+needle,1)
needle=' x=dict(utc=datetime.now(timezone.utc).isoformat(),'
assert s.count(needle)==1
s=s.replace(needle," x=dict(completed_technical_nonpass_scopes=sorted(set(prior.get('completed_technical_nonpass_scopes',[]))|({'E901'}if 'E901'in{x['scope']for x in older+new}else set())),utc=datetime.now(timezone.utc).isoformat(),",1)
ast.parse(s)
with (R/new).open('xb') as f:f.write(s.encode('utf8'))
assert (R/old).read_bytes()==b
write('logs/checkpoint_v9_E901_extension_20261020.json',dict(utc=now(),
    source=old,source_SHA256=hashlib.sha256(b).hexdigest(),target=new,target_SHA256=sha(new),
    old_helper_unchanged=True,change='Admit exact complete E901 technical nonpass, track separately from16 original partials, preserve original negative final and positive-report absence',
    original_partial_semantics_and_all_other_scope_gates_unchanged=True))
print('Checkpointv9 preserves E901 original technical nonpass separately from16 original partials.')
