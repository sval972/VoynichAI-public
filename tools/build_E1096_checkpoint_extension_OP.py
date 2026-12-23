from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
old='tools/checkpoint_selected_scopes_target1_v52_stream.py';t=(R/old).read_text();edits=[]
def change(a,b):
    global t
    assert t.count(a)==1;t=t.replace(a,b);edits.append(dict(old=a,new=b,count=1))
change('def run(number,prior_path,scopes,remaining):\n',"""def run(number,prior_path,scopes,remaining):
 assert 'E1096' not in scopes,'E1096 is a separate owned technical nonpass'
 from tools.E1096_technical_preservation import check as owned_extension_check
 assert owned_extension_check()
 owned_extension_path='logs/resume_20261023_checkpoint308_E1096_technical_extension.json';owned_extension=read(owned_extension_path)
 assert owned_extension['status']=='COMPLETED_OWNED_TECHNICAL_NONPASS_EXTENSION_NOT_A_NEW_SCIENTIFIC_CHECKPOINT' and owned_extension['closed_scopes']==392 and owned_extension['original_P0_partials']==31 and owned_extension['E1096_registered_GET_calls']==0
 for p,h in owned_extension['bindings'].items():assert sha(p)==h,p
 owned_extension_link=dict(scope='E1096',path=owned_extension_path,sha256=sha(owned_extension_path),scientific_closure_count_added=0,original_partial_count_added=0,source_GET_calls=0)
""")
change("completed_technical_nonpass_scopes=sorted({'E901','E933','E1070','E1073','E1095'}","completed_technical_nonpass_scopes=sorted({'E901','E933','E1070','E1073','E1095','E1096'}")
change('preserved_separate_technical_extension_links=[extension_link]','preserved_separate_technical_extension_links=[extension_link,owned_extension_link]')
ast.parse(t);(R/'tools/checkpoint_selected_scopes_target1_v54_stream.py').open('x',encoding='utf8').write(t)
t=(R/'tools/checkpoint_selected_scopes_target1_v53_stream.py').read_text().replace('v52_stream','v54_stream');ast.parse(t);(R/'tools/checkpoint_selected_scopes_target1_v55_stream.py').open('x',encoding='utf8').write(t)
t=(R/'tools/checkpoint_next_closed_scope_OP_v32.py').read_text().replace('v53_stream','v55_stream');at=t.index('scope=sys.argv[1]');addition="q=read('data/metadata/E1096_checkpoint_extension_qualification.json');assert q['status']=='PASS'\nfor p,h in q['bindings'].items():assert sha(p)==h\ng=read('logs/storage_resume_2026_10_03/OP_E1096_checkpoint_extension_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']\n"
t=t[:at]+addition+t[at:];ast.parse(t);(R/'tools/checkpoint_next_closed_scope_OP_v33.py').open('x',encoding='utf8').write(t)
write('data/metadata/E1096_checkpoint_extension_changes.json',dict(utc=now(),unchanged_prior=old,unchanged_prior_SHA256=sha(old),edits=edits,wrapper_added_qualification=addition,no_scientific_count_or_partial_count_change=True))
print('E1096 additive bridge54/55/wrapper33 defined; older guards unchanged.')
