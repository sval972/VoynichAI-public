from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E625_audit_method_freeze.json')['bindings'])
g=load('logs/storage_resume_2026_10_03/E625_INDEPENDENT_CONTROL_TABLE_AUDIT_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
old=Path('tools/verify_E625_control_tables.py');new=Path('tools/verify_E625_control_tables_v2.py');assert not new.exists();t=old.read_text(encoding='utf8');bad="prior[q['question_id']]['ORDINARY']['status']";assert t.count(bad)==1;t=t.replace(bad,"prior[q['question_id']]['ordinary_status']")
needle="    for group,table in zip(s['observed_option_groups'],t['tables']):";assert t.count(needle)==1;t=t.replace(needle,"    assert len(t['tables'])==len(s['observed_option_groups'])\n    if t['status']=='COMPLETE':assert all(x['status']=='COMPLETE' for x in t['tables'])\n"+needle)
t=t.replace("['preregistration','output_freeze','audit_method_freeze']","['preregistration','output_freeze','audit_method_freeze','audit_schema_amendment_v2']");new.write_text(t,encoding='utf8')
paths=[old.as_posix(),new.as_posix(),'tools/amend_E625_audit_schema_v2.py','logs/storage_resume_2026_10_03/E625_INDEPENDENT_CONTROL_TABLE_AUDIT_guard.json','logs/storage_resume_2026_10_03/E625_INDEPENDENT_CONTROL_TABLE_AUDIT.log'];dump(Path('data/metadata/E625_audit_schema_amendment_v2.json'),dict(created_utc=datetime.now(timezone.utc).isoformat(),before_corrected_audit=True,bindings={x:sha(x) for x in paths},reason='Original audit completed literal/table/teacher checks but retrospective baseline comparison used wrong E623 answer schema. Read existing ordinary_status field; additionally assert table/group count and aggregate completeness.',no_fresh_search_or_data_changed=True,original_failure_preserved=True))
print(dict(status='V2_AUDIT_SCHEMA_REGISTERED'))
