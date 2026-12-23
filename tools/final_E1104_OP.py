"""Complete provenance/terminal/semantic contract; unassessed semantics is a completed scope."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
from tools.E1104_semantics import envelope,anchor
f=freeze_check();controller_gate();authorized()
for tag in ('registration','contexts','qualification','freeze','launch','actual','observer_assessment','assessment_check'):
    guard('OP_E1104_'+tag+'_v1')
actual=guard('OP_E1104_actual_v1');prep=read(BASE+'/actual/preparation.json')
assert prep['creator_pid']==actual['worker_pid'] and prep['all_children_ended'] is True
pair_record=read(BASE+'/actual/pair.json');actors=pair_record['actors'];raw=validate_pair(actors,'REAL_SOURCE')
assert all(a['terminal']['parent_pid']==actual['worker_pid'] for a in actors)
assert raw==local(BASE+'/actual/prepared/payload.bin').read_bytes()
expected=display(raw);receipt=read(BASE+'/actual/transport/receipt.json')
assert receipt['status']=='COMPLETE_EXACT_WHOLE_RECEIPT'
original=local(BASE+'/actual/transport/original_typed_return.json').read_bytes()
assert hashlib.sha256(original).hexdigest()==receipt['original_SHA256']
exact_return(strict(original),expected);second.whole_return(original,expected)
terminal=read(BASE+'/actual/transport/display_command_terminal.json')
assert type(terminal['exit_code']) is int and terminal['exit_code']==0 and terminal['complete_exact_output_received'] is True
texts=strict(raw)['witnesses'];assessment=read(BASE+'/semantic_assessment.json')
primary=envelope(assessment,texts)
check=read(BASE+'/semantic_check.json');assert check['primary'] is primary and check['independent_semantic_verification'] is False
notes=read(BASE+'/observer_notes.json')
for role,note in notes['notes'].items():
    for key in ('word_composition_and_spacing','glyph_definition','indicator_definition','ineligible_complete_derivation_candidate'):
        anchor(texts[role],note[key])
paths=set(f['bindings']);paths.add(FREEZE)
for folder in (BASE+'/actual',BASE+'/context_capture'):
    paths.update(p.relative_to(R).as_posix() for p in local(folder).rglob('*') if p.is_file())
paths.update([BASE+'/semantic_assessment.json',BASE+'/observer_notes.json',BASE+'/semantic_check.json',
              BASE+'/launch_permit.json','tools/final_E1104_OP.py','tools/record_E1104_observer_assessment_OP.py'])
write(BASE+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',
      P1='COMPLETE_NEW_AUTHORIZED_READING_GRAPHIC_DEPENDENT_CONTENT_UNASSESSED',prediction_pass=primary,
      all_owned_children_ended=True,creator_pid=os.getpid(),bindings={p:sha(p) for p in sorted(paths)},
      actual_source_reader_processes=2,complete_paired_source_windows=1,new_GETs=0,
      source_page=3,source_SHA256=read(SPEC)['source_SHA256'],source_pages_requested=[3],
      source_identity_version_authority='UNVERIFIED',dependent_development=True,
      semantic_observers=1,independent_semantic_verification=False,
      E1092_original_partial_unchanged=True,not_a_new_original_partial=True,
      word_composition_statement_supported=True,two_complete_textual_derivations_established=False,
      payload_bytes=len(raw),display_bytes=len(expected),original_typed_return_bytes=len(original),
      OP014_deferred=True))
print('E1104 complete source provenance/receipt/anchor audit; semantic primary',primary,'; no new original partial.')
