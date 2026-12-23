"""Documentary anchors only; no full alphabet, physical word or native gate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E835_io as io
fields={}
for key,page,index,summary in [
 ('ASSIGNMENT_RULE',85,3,'The first secret-writing rule changes particle significations to other letters. This is a source instruction, not a recovered complete assignment table.'),
 ('WORKED_EXAMPLE',86,1,'The first-rule discussion directly supplies a next-letter ordinary-writing analogy with final Z expressed as doubled A. This is a complete single-letter illustration, not an independently derived physical shorthand word or a full alphabet.'),
 ('SCOPE_OR_BOUNDARY',85,1,'The added secret-writing rules are explicitly practised together with the earlier compendious-writing rules. This preserves a dependency, not an independently complete reader-key agreement.'),
 ('LIMITATION_OR_CHOICE',86,2,'The source permits changing every particle or as many/few as thought good. Freeze a chosen table and scope before any controlled forward test; do not assume every sign changes.')]:
 literal=io.read(io.BASE+f'/observations/{page:02}_observation.json')['visible_literals'][index];assert literal['role']=='RULE_'+key
 fields[key]=dict(PDF_page=page,literal_index=index,value=literal['text'],rule_summary=summary,relation_confidence='HIGH',basis='DIRECT_PROSE')
io.write(io.BASE+'/observations/instruction_decision.json',dict(utc=io.now(),instruction_fields=fields,P1='FOUR_INSTRUCTION_RECORDS_LOCATED',P2='FIXED_WINDOW_READING_ONLY',worked_example_scope='ONE_ORDINARY_LETTER_CASE_IN_EXPLICIT_ANALOGY_NOT_FULL_PHYSICAL_WORD',complete_reader_agreement_unknown=True,full_alphabet_and_place_policy_unknown=True,E817_original_partial_not_repaired=True,E834_physical_not_ready_unchanged=True))
