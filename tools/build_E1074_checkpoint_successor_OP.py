"""Add one original source-delivery partial without changing earlier checkpoint code."""
from pathlib import Path
import sys,json,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old=R/'tools/checkpoint_selected_scopes_target1_v40_stream.py';text=old.read_text();edits=[]
def change(a,b,count=1):
    global text
    assert text.count(a)==count,(a,text.count(a));text=text.replace(a,b);edits.append(dict(old=a,new=b,count=count))
change('26,27,28]','26,27,28,29]')
change("'E988','E995','E1053']", "'E988','E995','E1053','E1074']")
change("({'E1053':", "({'E1074':'PARTIAL_ORIGINAL_SOURCE_TEXT_DELIVERY_TRUNCATED','E1053':")
change("  if scope=='E1053':", "  if scope=='E1074':\n   from tools.E1074_partial_preservation import check as new_partial_check\n   assert new_partial_check()and scope not in exceptions;exceptions[scope]=a['P0']\n  if scope=='E1053':")
change('from tools.E1053_partial_preservation import check','from tools.OP012_io import no_partial_backfill as check',2)
change("('OP_E1053_partial_closure_v1'if scope=='E1053'else", "('OP_E1074_partial_closure_v1'if scope=='E1074'else 'OP_E1053_partial_closure_v1'if scope=='E1053'else")
change(" if 'E1053'in exceptions:", " if 'E1074'in exceptions:\n  from tools.E1074_partial_preservation import check as new_partial_check\n  assert new_partial_check()\n if 'E1053'in exceptions:")
change("partial_count==(28 if 'E1053'in exceptions", "partial_count==(29 if 'E1074'in exceptions else 28 if 'E1053'in exceptions")
change("completed_technical_nonpass_scopes=sorted(set(prior.get('completed_technical_nonpass_scopes',[]))|", "completed_technical_nonpass_scopes=sorted({'E901','E933','E1070','E1073'}|set(prior.get('completed_technical_nonpass_scopes',[]))|")
path='tools/checkpoint_selected_scopes_target1_v42_stream.py';(R/path).open('x',encoding='utf8',newline='\n').write(text);ast.parse(text)
text=(R/'tools/checkpoint_selected_scopes_target1_v41_stream.py').read_text().replace('v40_stream','v42_stream');(R/'tools/checkpoint_selected_scopes_target1_v43_stream.py').open('x',encoding='utf8',newline='\n').write(text)
text=(R/'tools/checkpoint_next_closed_scope_OP_v26.py').read_text().replace('v41_stream','v43_stream').replace('E1054_checkpoint_successor_qualification','E1074_partial_checkpoint_qualification');(R/'tools/checkpoint_next_closed_scope_OP_v27.py').open('x',encoding='utf8',newline='\n').write(text)
write('data/metadata/E1074_checkpoint_successor_changes.json',dict(utc=now(),unchanged_prior=old.relative_to(R).as_posix(),unchanged_prior_SHA256=sha(old.relative_to(R).as_posix()),edits=edits,old_E1053_private_aggregate_not_read=True,source_delivery_partial_added=True))
print('E1074 additive checkpoint successor created; prior helpers unchanged, E1053 preserved by stat-only absence check.')
