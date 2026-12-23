"""Add one required-worker partial; leave all previous checkpoint editions intact."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/checkpoint_selected_scopes_target1_v42_stream.py';text=(R/old).read_text();edits=[]
def change(a,b,count=1):
    global text
    assert text.count(a)==count,(a,text.count(a));text=text.replace(a,b);edits.append(dict(old=a,new=b,count=count))
change('26,27,28,29]','26,27,28,29,30]')
change("'E995','E1053','E1074']","'E995','E1053','E1074','E1086']")
change("({'E1074':","({'E1086':'PARTIAL_REQUIRED_WORKERS_PRE_EXTRACTION_RUNTIME_MISMATCH','E1074':")
change("  if scope=='E1074':","  if scope=='E1086':\n   from tools.E1086_partial_preservation import check as newest_partial_check\n   assert newest_partial_check()and scope not in exceptions;exceptions[scope]=a['P0']\n  if scope=='E1074':")
change("[('OP_E995_partial_closure_v1' if scope=='E995'", "[('OP_E1086_partial_closure_v1' if scope=='E1086' else 'OP_E995_partial_closure_v1' if scope=='E995'")
change("('OP_E1074_partial_closure_v1'if scope=='E1074'else", "('OP_E1086_partial_closure_v1'if scope=='E1086'else 'OP_E1074_partial_closure_v1'if scope=='E1074'else")
change(" if 'E1074'in exceptions:"," if 'E1086'in exceptions:\n  from tools.E1086_partial_preservation import check as newest_partial_check\n  assert newest_partial_check()\n if 'E1074'in exceptions:")
change("partial_count==(29 if 'E1074'in exceptions", "partial_count==(30 if 'E1086'in exceptions else 29 if 'E1074'in exceptions")
path='tools/checkpoint_selected_scopes_target1_v44_stream.py';(R/path).open('x',encoding='utf8',newline='\n').write(text);ast.parse(text)
wrapped=(R/'tools/checkpoint_selected_scopes_target1_v43_stream.py').read_text().replace('v42_stream','v44_stream');(R/'tools/checkpoint_selected_scopes_target1_v45_stream.py').open('x',encoding='utf8',newline='\n').write(wrapped)
wrapped=(R/'tools/checkpoint_next_closed_scope_OP_v27.py').read_text().replace('v43_stream','v45_stream').replace('E1074_partial_checkpoint_qualification','E1086_partial_checkpoint_qualification').replace('22October2026','23October2026');(R/'tools/checkpoint_next_closed_scope_OP_v28.py').open('x',encoding='utf8',newline='\n').write(wrapped)
write('data/metadata/E1086_checkpoint_successor_changes.json',dict(utc=now(),unchanged_prior=old,unchanged_prior_SHA256=sha(old),edits=edits,source_text_not_read=True))
print('E1086 additive checkpoint helpers44/45/wrapper28 created; older helpers unchanged.')
