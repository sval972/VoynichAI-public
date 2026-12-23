from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
s=(R/'tools/close_web_locator_scope_OP_v1.py').read_text('utf8')
s=s.replace("assert len(a['processes'])==2", "assert len(a['processes'])==2\nparent_pid=io.guard('OP_'+scope+'_final_v1')['worker_pid']\nouter_terminal=None\nif scope=='E953':\n cfg=root+'/final_config.json';assert io.sha(cfg)==io.read(io.FREEZE)['bindings'][cfg]\n outer_terminal=cfg.removesuffix('.json')+'_controller_terminal.json';t=io.read(outer_terminal);assert t['parent_pid']==parent_pid and t['returncode']==0 and t['child_ended']and not t['timeout'];parent_pid=t['child_pid']\n for label in ['stdout','stderr']:\n  raw=t[label+'_raw'];assert io.sha(raw['path'])==raw['sha256']and io.local(raw['path']).stat().st_size==raw['bytes']")
s=s.replace("t['parent_pid']==l['parent_pid']==io.guard('OP_'+scope+'_final_v1')['worker_pid']", "t['parent_pid']==l['parent_pid']==parent_pid")
s=s.replace("extra=[archive,draft,plan_path,'tools/close_web_locator_scope_OP_v1.py']", "extra=[archive,draft,plan_path,'tools/close_web_locator_scope_OP_v2.py']\nif outer_terminal:\n extra += [p.relative_to(R).as_posix()for p in io.local(root).glob('final_config_controller*')if p.is_file()]")
old="for label in ['registration','release']:extra += [x.relative_to(R).as_posix()for x in io.local('logs/operational_lint/'+scope+'_'+label+'_v1').iterdir()if x.is_file()]"
new="for label in ['registration','release']:\n folder=io.local('logs/operational_lint/'+scope+'_'+label+'_v1')\n if folder.is_dir():extra += [x.relative_to(R).as_posix()for x in folder.iterdir()if x.is_file()]\n else:assert scope=='E953'and label=='registration' # No original registration lint receipt was created; do not fabricate one."
assert old in s;s=s.replace(old,new);ast.parse(s);(R/'tools/close_web_locator_scope_OP_v2.py').open('x',encoding='utf8').write(s)
(R/'tools/close_E953.py').open('x',encoding='utf8').write("from pathlib import Path\nimport sys,runpy\nR=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));sys.argv=['tools/close_web_locator_scope_OP_v2.py','E953'];runpy.run_path(str(R/sys.argv[0]),run_name='__main__')\n")
write('data/metadata/E953_closure_plan.json',dict(utc=now(),report_path='reports/E953_BELLASO_LOCATOR_NEGATIVE_REPORT.md',report_draft='reports/E953_BELLASO_LOCATOR_REPORT_draft.md',expected_projection_metadata=dict(representation='STRING',full_representation_scalars=67,serialized_return_bytes=70,window_scalars=67,unread_remainder_scalars=0,window_UTF8_SHA256='16ec7624db2ae01bffc621a7f02bf7da483925d597e602db957bc70f171833f1',selected_URL=None,prediction_pass=False,tool_raised=False),guard_tags=['OP_E953_registration_v2','OP_E953_build_v1','OP_E953_qualification_v1','OP_E953_outer_qualification_v1','OP_E953_freezer_preparation_v1','OP_E953_freeze_v1','OP_E953_launch_gate_v1','OP_E953_authorize_call_v1','OP_E953_final_v1','OP_E953_reading_prepare_v1','OP_E953_reading_return_v1'],scope_description='One proposed Bellaso-cifra BNF catalogue query, literal-pointer presence only',qualified_discovery_facts=dict(empty_managed_return_only=True,work_author_title_edition_date_and_rules_UNASSESSED=True,no_record_or_source_opened=True,no_absence_or_historical_family_inference=True,public_native_material_identified=False,exact_outer_config_unchanged=True,actual_driver_and_both_actors_ended=True,original_registration_lint_receipt_not_created=True),closed_scopes=253,previous_latest_id='E952',latest_state_text='''## Latest E953 — proposed catalogue query supplies no record pointer

P0PASS/NO_CANDIDATE_IN_REGISTERED_WINDOW/False. ONE Bellaso-cifra BNFquery,
STRING67/serialized70/window67/tail0/no candidates. Work/author/title/date/edition/
rules UNASSESSED; not work absence. Query CLOSED/no copy/client/edition/requery.
reports/E953_BELLASO_LOCATOR_NEGATIVE_REPORT.md. Same exact immutable-config
outer passed owned complete/failure controls and actual outer+driver+two actors
ended; frozen config unchanged. E952 originals/GRPOLY closure unchanged.''',next_state_text='''## Immediate next — reassess evidence-producing alternatives

No further similar catalogue query by default after E931/E953empty returns.
Review open named mechanism or independently checkable evidence questions;
register a distinct prediction before any new source/native operation. Exact
outer-entry qualification and old failed gates/closed holds remain mandatory.''',closure_note='E953 CLOSED P0PASS/NO_CANDIDATE_IN_REGISTERED_WINDOW/False; one Bellaso-cifra BNFquery67scalars/no record/rulesUNASSESSED/no absence inference/no followup; exactouter-qualified/actualouter-driver-twoactorsended/configunchanged;253closed18oldpartials.'))
print('E953 closure plan and nested-controller receipt audit prepared; no new source read.')
