"""One observer's post-receipt assessment; mechanical literal anchoring without source redisplay."""
from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E1104_operations import *
freeze_check();guard('OP_E1104_actual_v1')
receipt=read(BASE+'/actual/transport/receipt.json')
assert receipt['status']=='COMPLETE_EXACT_WHOLE_RECEIPT'
assert read(BASE+'/actual/transport/display_command_terminal.json')['complete_exact_output_received'] is True
texts=strict(local(BASE+'/actual/prepared/payload.bin').read_bytes())['witnesses']
def section(text,start,end):
    i=text.index(start);j=text.index(end,i)+len(end)
    return dict(start=i,end=j,quote=text[i:j])
witnesses={};notes={}
for role,text in texts.items():
    composition=section(text,'A Bliss-character used by itself','Can be called word or Blissymbolics word when context requires.')
    witnesses[role]=dict(readability='GRAPHIC_DEPENDENT',composition=composition,derivations=[],
        missing_or_uncertain='The complete page states word/character composition and spacing, but does not establish two complete textual derivations with named components, operation/order and resulting word. The bank example identifies a house character and a two-character word, while the other constituent is presented as an unverified extracted glyph code. The opening six glosses depend on graphics. No names or operations are inferred from those codes or remembered Bliss examples. A missing graphical interpretation is unassessed, not textual evidence that the system lacks such rules.',
        first_two_eligible_order_attested=True)
    notes[role]=dict(
        word_composition_and_spacing=composition,
        glyph_definition=section(text,'The actual drawn or printed representation','legibility for some users.'),
        indicator_definition=section(text,'Small Bliss-characters which are placed above other characters','acute accent combines over the letter “á”.'),
        ineligible_complete_derivation_candidate=section(text,'In Blissymbolics, “','word ‘bank’.'),
        candidate_reason='Only one explicit two-character result is discussed; a second component name and a complete source-bound physical operation are not supplied textually. Do not decode font substitution characters or promote house/bank to two complete multi-component derivations.',
        opening_glosses_not_whole_derivations=['hospital, clinic','school','university','bank','greenhouse','library'],
        identity_legal_date_prose='QUARANTINED_UNASSESSED_NO_FIRST_PAGE_IDENTITY_RECOVERY')
assessment=dict(experiment='E1104',physical_page=3,primary=None,witnesses=witnesses,
    compatibility='COMPATIBLE',semantic_observers=1,
    explanation='Both whole text witnesses support an explicit character/word composition definition and spacing/indicator statements. Neither establishes the registered conjunction of that rule with two complete textual word-building derivations. The opening illustrated examples and codepoint strings require unverified graphic interpretation. Preserve primary None/GRAPHIC_DEPENDENT rather than inventing component meanings, combining parsers, claiming absence or upgrading the old E1092 partial.')
write(BASE+'/semantic_assessment.json',dict(source_SHA256=read(SPEC)['source_SHA256'],physical_page=3,assessment=assessment))
write(BASE+'/observer_notes.json',dict(utc=now(),semantic_observers=1,notes=notes,
      repeated_source_window_display=False,source_PDF_or_old_private_return_reads=0,
      new_prepared_witness_texts_mechanically_read_for_literal_anchors=True,
      independent_semantic_or_physical_verification=False))
print('E1104 one-observer assessment recorded: primary None; composition statements supported; graphic-dependent derivations unassessed.')
