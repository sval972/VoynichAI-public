"""Additive original receipt-partial support; preserve all old checkpoint editions."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/checkpoint_selected_scopes_target1_v48_stream.py';text=(R/old).read_text();edits=[]
def change(a,b,count=1):
    global text
    assert text.count(a)==count,(a,text.count(a));text=text.replace(a,b);edits.append(dict(old=a,new=b,count=count))
change('28,29,30]','28,29,30,31]')
change("'E995','E1053','E1074','E1086']","'E995','E1053','E1074','E1086','E1092']")
change("({'E1086':","({'E1092':'PARTIAL_ORIGINAL_SOURCE_TEXT_RECEIPT_BYTE_MISMATCH','E1086':")
change("  if scope=='E1086':","  if scope=='E1092':\n   from tools.E1092_partial_preservation import check as receipt_partial_check\n   assert receipt_partial_check()and scope not in exceptions;exceptions[scope]=a['P0']\n  if scope=='E1086':")
change("[('OP_E1090_run_v1' if scope=='E1090'", "[('OP_E1092_partial_closure_v1' if scope=='E1092' else 'OP_E1090_run_v1' if scope=='E1090'")
change("('OP_E1086_partial_closure_v1'if scope=='E1086'else", "('OP_E1092_partial_closure_v1'if scope=='E1092'else 'OP_E1086_partial_closure_v1'if scope=='E1086'else")
change(" if 'E1086'in exceptions:"," if 'E1092'in exceptions:\n  from tools.E1092_partial_preservation import check as receipt_partial_check\n  assert receipt_partial_check()\n if 'E1086'in exceptions:")
change("partial_count==(30 if 'E1086'in exceptions", "partial_count==(31 if 'E1092'in exceptions else 30 if 'E1086'in exceptions")
p='tools/checkpoint_selected_scopes_target1_v50_stream.py';ast.parse(text);(R/p).open('x',encoding='utf8').write(text)
t=(R/'tools/checkpoint_selected_scopes_target1_v49_stream.py').read_text().replace('v48_stream','v50_stream');ast.parse(t);(R/'tools/checkpoint_selected_scopes_target1_v51_stream.py').open('x',encoding='utf8').write(t)
t=(R/'tools/checkpoint_next_closed_scope_OP_v30.py').read_text().replace('v49_stream','v51_stream')
at=t.index('scope=sys.argv[1]')
t=t[:at]+"q=read('data/metadata/E1092_partial_checkpoint_qualification.json');assert q['status']=='PASS'\nfor p,h in q['bindings'].items():assert sha(p)==h\ng=read('logs/storage_resume_2026_10_03/OP_E1092_partial_checkpoint_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']\n"+t[at:]
ast.parse(t);(R/'tools/checkpoint_next_closed_scope_OP_v31.py').open('x',encoding='utf8').write(t)
write('data/metadata/E1092_checkpoint_successor_changes.json',dict(utc=now(),unchanged_prior=old,unchanged_prior_SHA256=sha(old),edits=edits,source_text_not_read=True))
print('E1092 additive checkpoint50/51/wrapper31 prepared; old helpers unchanged; no source parse.')
