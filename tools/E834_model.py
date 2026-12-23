"""A declared evidence audit, not automated interpretation of historical prose."""
import copy

STATUSES=['REQUIRES_INPUT_ORACLE','PARTIAL_PHYSICAL','DOCUMENTED_SYMBOLIC','UNKNOWN_PHYSICAL','PERMITTED_POLICY_CHOICE','CONTEXT_DEPENDENT','PERMITTED_POLICY_CHOICE','UNKNOWN_PHYSICAL','DOCUMENTED_SYMBOLIC','EXTERNAL_VOCABULARY_REQUIRED']
NOTES=[
 'The same written ui has two source sound outcomes. Supply sound/syllable information or qualify preprocessing; do not infer it from ui alone.',
 'Four qualitative printed prototypes do not constitute a full physical inventory. Shared s,c,t row and uncertain word joins remain.',
 'Armes explicitly supplies the local a-to-r-to-m-to-s carrier chain. This documentary rule does not supply physical masks or a full word decoder.',
 'The frozen two-worked-example field is null; the later four-form reading explicitly did not upgrade it.',
 'The reader may assign words to defective categories. Freeze and disclose a legal assignment policy rather than requiring historical uniqueness.',
 'Vowel-initial AND regularly-affixed defectives change to their syllable in composition, not their ordinary whole word. Both conditions matter.',
 'Consecutive eligible vowel/H words in vowel order may share a carrier. Freeze a legal policy; do not impose sorting, maximal grouping or uniqueness.',
 'The line-initial analogy is recorded but its physical carrier remains null. Editorial reference cannot fill this distinct requirement.',
 'Single-word and multiword repeats have distinct marks; repetitions once/twice add to the original. Separated single words are excluded; antecedent geometry remains unknown.',
 'Some omission rules are for general sense rather than verbatim. Subject/writer phrases and semantic contraction need external vocabulary/context for inverse wording.'
]

def literal(scope,page,index,role,text):
 return dict(path=f'results/{scope}/v1/observations/{page:02}_observation.json',kind='literal',PDF_page=page,index=index,role=role,text=text)
def field(path,keys,value):return dict(path=path,kind='field',keys=keys,value=value)
EVIDENCE=[
 [literal('E822',25,4,'SOURCE_UI_U_DOMINANT_CASE','When in ui, the sounde of u, is more heard then i. ui is a Diphthong, as in these wordes; suite, fruite.'),literal('E822',25,5,'SOURCE_UI_I_DOMINANT_CASE','But when the sound of i is chiefest, u is a Liquid, as in the wordes; Build, guile.')],
 [field('results/E826/v1/observations/form_decision.json',['P1'],'FOUR_PRINTED_FORMS_RECORDED'),field('results/E826/v1/observations/form_decision.json',['word_component_linkage'],'MEDIUM')],
 [literal('E824',32,0,'RULE_COMPOSITION_CONSTRAINT','as in the word Armes, r is affixed to a in the Aphthonge place thereof: m is affixed to r in Aphthonge place of r: and s to m in the Aphthonge place of m:')],
 [field('results/E824/v1/observations/instruction_decision.json',['instruction_fields','WORKED_EXAMPLES'],None),field('results/E826/v1/observations/form_decision.json',['two_example_gate_not_upgraded'],True)],
 [literal('E830',46,3,'SOURCE_READER_ASSIGNMENT','the Reader may referre what wordes he thinketh best:')],
 [literal('E830',52,1,'SOURCE_CONTEXTUAL_SYLLABLE_EXCEPTION','For Defectiues beginning with a Vowell, and regularly affixed, when they are vsed in composition, do not signifie their proper defectiue word, but that syllable onely which they note:')],
 [literal('E831',59,0,'RULE_GROUPING_RULE','they may all of them be referred, as Disiunctes, to the same great Character:'),literal('E831',59,1,'SOURCE_GROUPING_EXAMPLE_SENTENCE','Wo to them that are at ease in Sion.')],
 [literal('E832',61,0,'RULE_LINE_INITIAL_RULE','be noted, as if it belonged as finall Syllable to an other word before going:'),field('results/E832/v1/observations/instruction_decision.json',['instruction_fields','REFERENCE_RULE'],None)],
 [literal('E832',68,3,'SOURCE_IMMEDIATE_WORD_REPEAT_COUNT','Single, if it be repeated but once: Double, if it be repeated twice.'),literal('E833',69,1,'RULE_REPEAT_RULE','If it be repeated twice, the line must curue vp a little at the end of the last word:'),literal('E833',69,4,'SOURCE_MEDIATE_REPEAT_REFERENCE','the wordes before vnderlined, are there againe to be repeated,'),literal('E833',70,3,'RULE_LIMITATION_OR_CHOICE','For Mediate repetitions of one Worde, are not to be respected:')],
 [literal('E833',70,1,'SOURCE_SENSE_ONLY_REPORTING_SCOPE','we haue vse onely when we would write the generall sence of a speech deliuered, and not verbatim euery word thereof:'),literal('E833',70,2,'SOURCE_USER_PHRASE_VOCABULARY','Euery man according to the subiect of his Writing vseth seuerall Phrases:'),literal('E833',71,2,'SOURCE_SEMANTIC_CONTRACTION','of the sence of more Wordes into one,')]
]

def check_evidence(item,records):
 o=records[item['path']]
 if item['kind']=='literal':
  if type(o['PDF_page']) is not int or o['PDF_page']!=item['PDF_page'] or o['view_status']!='COMPLETE':raise ValueError('page/status')
  z=o['visible_literals'][item['index']]
  if (z['role'],z['text'],z['confidence'])!=(item['role'],item['text'],'HIGH'):raise ValueError('literal')
 else:
  for key in item['keys']:o=o[key]
  if type(o) is not type(item['value']) or o!=item['value']:raise ValueError('field')

def produce(records):
 for row in EVIDENCE:
  for item in row:check_evidence(item,records)
 return dict(rows=[dict(id=f'R{i+1:02}',status=STATUSES[i],evidence=copy.deepcopy(EVIDENCE[i]),explanation=NOTES[i]) for i in range(10)],physical_forward_readiness='NOT_READY',full_inverse_native_readiness='NOT_READY',historical_unique_encoder_required=False,legal_policy_can_be_frozen=True,semantics_observers=1,external_review=False,new_raw_or_view_exposure=False,language_key_translation_established=False,scope='EXISTING_1602_RECORDS_ONLY',interpretive_statuses_preregistered=True,physical_blockers=['R02','R04','R08'])
