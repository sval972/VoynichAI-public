"""Separate record checker: no producer import; semantic judgment is not automated."""

def check(value,records):
 expected={
 'R01':('REQUIRES_INPUT_ORACLE',[('E822',25,4,'SOURCE_UI_U_DOMINANT_CASE'),('E822',25,5,'SOURCE_UI_I_DOMINANT_CASE')]),
 'R02':('PARTIAL_PHYSICAL',[('results/E826/v1/observations/form_decision.json',['P1'],'FOUR_PRINTED_FORMS_RECORDED'),('results/E826/v1/observations/form_decision.json',['word_component_linkage'],'MEDIUM')]),
 'R03':('DOCUMENTED_SYMBOLIC',[('E824',32,0,'RULE_COMPOSITION_CONSTRAINT')]),
 'R04':('UNKNOWN_PHYSICAL',[('results/E824/v1/observations/instruction_decision.json',['instruction_fields','WORKED_EXAMPLES'],None),('results/E826/v1/observations/form_decision.json',['two_example_gate_not_upgraded'],True)]),
 'R05':('PERMITTED_POLICY_CHOICE',[('E830',46,3,'SOURCE_READER_ASSIGNMENT')]),
 'R06':('CONTEXT_DEPENDENT',[('E830',52,1,'SOURCE_CONTEXTUAL_SYLLABLE_EXCEPTION')]),
 'R07':('PERMITTED_POLICY_CHOICE',[('E831',59,0,'RULE_GROUPING_RULE'),('E831',59,1,'SOURCE_GROUPING_EXAMPLE_SENTENCE')]),
 'R08':('UNKNOWN_PHYSICAL',[('E832',61,0,'RULE_LINE_INITIAL_RULE'),('results/E832/v1/observations/instruction_decision.json',['instruction_fields','REFERENCE_RULE'],None)]),
 'R09':('DOCUMENTED_SYMBOLIC',[('E832',68,3,'SOURCE_IMMEDIATE_WORD_REPEAT_COUNT'),('E833',69,1,'RULE_REPEAT_RULE'),('E833',69,4,'SOURCE_MEDIATE_REPEAT_REFERENCE'),('E833',70,3,'RULE_LIMITATION_OR_CHOICE')]),
 'R10':('EXTERNAL_VOCABULARY_REQUIRED',[('E833',70,1,'SOURCE_SENSE_ONLY_REPORTING_SCOPE'),('E833',70,2,'SOURCE_USER_PHRASE_VOCABULARY'),('E833',71,2,'SOURCE_SEMANTIC_CONTRACTION')])}
 assert type(value) is dict
 constants=dict(physical_forward_readiness='NOT_READY',full_inverse_native_readiness='NOT_READY',historical_unique_encoder_required=False,legal_policy_can_be_frozen=True,semantics_observers=1,external_review=False,new_raw_or_view_exposure=False,language_key_translation_established=False,scope='EXISTING_1602_RECORDS_ONLY',interpretive_statuses_preregistered=True,physical_blockers=['R02','R04','R08'])
 assert set(value)==set(constants)|{'rows'}
 for k,v in constants.items():assert type(value[k]) is type(v) and value[k]==v,k
 rows=value['rows'];assert type(rows) is list and len(rows)==10 and [r['id'] for r in rows]==list(expected)
 for row in rows:
  assert set(row)=={'id','status','evidence','explanation'} and type(row['explanation']) is str and row['explanation'].strip()
  status,anchors=expected[row['id']];assert row['status']==status and len(row['evidence'])==len(anchors)
  for anchor,item in zip(anchors,row['evidence']):
   if len(anchor)==4:
    scope,page,index,role=anchor;path=f'results/{scope}/v1/observations/{page:02}_observation.json';o=records[path]
    assert type(o['PDF_page']) is int and o['PDF_page']==page and o['view_status']=='COMPLETE'
    literal=o['visible_literals'][index]
    assert literal['role']==role and literal['confidence']=='HIGH'
    assert item==dict(path=path,kind='literal',PDF_page=page,index=index,role=role,text=literal['text']) and type(item['index']) is int
   else:
    path,keys,expected_value=anchor;o=records[path]
    for key in keys:o=o[key]
    assert type(o) is type(expected_value) and o==expected_value
    assert item==dict(path=path,kind='field',keys=keys,value=expected_value)
 return dict(status='PASS_DECLARED_RECORD_AUDIT',requirements_checked=10,physical_readiness='NOT_READY',inverse_native_readiness='NOT_READY',semantic_review_independent=False)
