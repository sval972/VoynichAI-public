"""Legacy adapter name; instruction records, not author identity."""
KEYS=('EVENT_DEFINITION','REFERENCE_DISTRIBUTION','SELECTION_POLICY','ALTERNATIVE_OR_LIMITATION')
def identity(observations,decision):
 f=decision['instruction_fields'];assert type(f)==dict and set(f)==set(KEYS)
 anchors=[];complete=True
 for key in KEYS:
  x=f[key]
  if x is None:complete=False;continue
  assert type(x)==dict and type(x.get('PDF_page'))==int and type(x.get('literal_index'))==int
  found=[o for o in observations if o['PDF_page']==x['PDF_page']];assert len(found)==1
  o=found[0];j=x['literal_index'];assert 0<=j<len(o['visible_literals']);v=o['visible_literals'][j]
  assert v['role']=='RULE_'+key and type(v['text'])==str and v['text'] and v['text']==x['value']
  text=x.get('rule_summary');confidence=x.get('relation_confidence');basis=x.get('basis')
  assert type(text)==str and confidence in ['HIGH','MEDIUM','LOW'] and basis in ['DIRECT_PROSE','LABELLED_DIAGRAM','DISPLAYED_EQUATION']
  complete=complete and bool(text.strip()) and confidence=='HIGH' and v['confidence']=='HIGH' and o['view_status']=='COMPLETE' and 25<=o['PDF_page']<=30
  anchors.append(dict(instruction=key,PDF_page=o['PDF_page'],literal_index=j,value=x['value'],confidence=v['confidence'],rule_summary=text,relation_confidence=confidence,basis=basis))
 return ('FOUR_METHOD_RECORDS_LOCATED' if complete and len(anchors)==4 else 'METHOD_RECORDS_PARTIAL_OR_UNKNOWN'),anchors
