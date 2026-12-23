"""Preserve a separate technical extension without adding a scientific closure."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/checkpoint_selected_scopes_target1_v50_stream.py';t=(R/old).read_text();edits=[]
def change(a,b):
    global t
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b);edits.append(dict(old=a,new=b,count=1))
change('def run(number,prior_path,scopes,remaining):\n', '''def run(number,prior_path,scopes,remaining):
 assert 'E1095' not in scopes,'E1095 is a separate completed technical extension, not a scientific closure'
 from tools.E1095_technical_preservation import check as technical_extension_check
 assert technical_extension_check()
 extension_path='logs/resume_20261023_checkpoint308_E1095_technical_extension.json';extension=read(extension_path)
 assert extension['status']=='COMPLETED_PRE_SOURCE_TECHNICAL_NONPASS_EXTENSION_NOT_A_NEW_SCIENTIFIC_CHECKPOINT' and extension['closed_scopes']==392 and extension['original_P0_partials']==31 and extension['E1095_registered_GET_calls']==0
 for p,h in extension['bindings'].items():assert sha(p)==h,p
 extension_link=dict(scope='E1095',path=extension_path,sha256=sha(extension_path),scientific_closure_count_added=0,original_partial_count_added=0,source_GET_calls=0)
''')
change("completed_technical_nonpass_scopes=sorted({'E901','E933','E1070','E1073'}", "completed_technical_nonpass_scopes=sorted({'E901','E933','E1070','E1073','E1095'}")
change('x=dict(fresh_conservative_source_quarantine_scopes=', 'x=dict(preserved_separate_technical_extension_links=[extension_link],fresh_conservative_source_quarantine_scopes=')
ast.parse(t);(R/'tools/checkpoint_selected_scopes_target1_v52_stream.py').open('x',encoding='utf8').write(t)
t=(R/'tools/checkpoint_selected_scopes_target1_v51_stream.py').read_text().replace('v50_stream','v52_stream');ast.parse(t);(R/'tools/checkpoint_selected_scopes_target1_v53_stream.py').open('x',encoding='utf8').write(t)
t=(R/'tools/checkpoint_next_closed_scope_OP_v31.py').read_text().replace('v51_stream','v53_stream');at=t.index('scope=sys.argv[1]')
addition="q=read('data/metadata/E1095_checkpoint_extension_qualification.json');assert q['status']=='PASS'\nfor p,h in q['bindings'].items():assert sha(p)==h\ng=read('logs/storage_resume_2026_10_03/OP_E1095_checkpoint_extension_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']\n"
t=t[:at]+addition+t[at:];ast.parse(t);(R/'tools/checkpoint_next_closed_scope_OP_v32.py').open('x',encoding='utf8').write(t)
write('data/metadata/E1095_checkpoint_extension_changes.json',dict(utc=now(),unchanged_prior=old,unchanged_prior_SHA256=sha(old),edits=edits,wrapper_added_qualification=addition,no_scientific_count_or_partial_count_change=True,no_runtime_file_or_source_read=True))
print('E1095 separate extension bridge52/53/wrapper32 created; no scientific closure/partial count changes or runtime reads.')
