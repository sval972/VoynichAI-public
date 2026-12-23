"""Record the source-bound documentary decision after the stopped reading."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E833_io as io
fields={}
for key,page,index,summary in [
 ('REPEAT_RULE',69,1,'An immediate multiword passage repeated twice uses an underline curving upward at the last word: two repetitions, three occurrences. This does not replace the separate single-word stroke rule.'),
 ('WORKED_EXAMPLE',69,2,'The My Loue sentence directly illustrates the repeated multiword passage. This association is documentary, not a complete physical derivation.'),
 ('SCOPE_OR_BOUNDARY',69,3,'For a mediate multiword repetition, a later short line under the preceding word at the distinction refers back to the earlier underlined words. Unique antecedent resolution and physical ownership are not established.'),
 ('LIMITATION_OR_CHOICE',70,3,'The notes expressly exclude mediate repetitions of a single word from this shortcut; Time is written with its proper character at each separated occurrence.')]:
 literal=io.read(io.BASE+f'/observations/{page:02}_observation.json')['visible_literals'][index]
 assert literal['role']=='RULE_'+key
 fields[key]=dict(PDF_page=page,literal_index=index,value=literal['text'],rule_summary=summary,relation_confidence='HIGH',basis='DIRECT_PROSE')
io.write(io.BASE+'/observations/instruction_decision.json',dict(utc=io.now(),instruction_fields=fields,P1='FOUR_INSTRUCTION_RECORDS_LOCATED',P2='PARTIAL',page73_truncated_unread=True,later_intents_stopped=True,full_encoder='NOT_READY'))
