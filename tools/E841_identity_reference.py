"""Separate four-instruction record gate; semantic reading remains one observer."""
def identity(obs,d):
 fs=d['instruction_fields'];keys=['EVENT_DEFINITION','REFERENCE_DISTRIBUTION','SELECTION_POLICY','ALTERNATIVE_OR_LIMITATION']
 assert isinstance(fs,dict) and sorted(fs)==sorted(keys)
 result=[];ready=True
 for key in keys:
  item=fs[key]
  if item is None:ready=False;continue
  assert isinstance(item,dict) and type(item.get('PDF_page')) is int and type(item.get('literal_index')) is int
  matches=list(filter(lambda z:z['PDF_page']==item['PDF_page'],obs));assert len(matches)==1
  page=matches[0];at=item['literal_index'];values=page['visible_literals'];assert at>=0 and at<len(values)
  literal=values[at];assert literal['role']=='RULE_'+key and isinstance(literal['text'],str) and literal['text'] and literal['text']==item['value']
  text=item.get('rule_summary');quality=item.get('relation_confidence');basis=item.get('basis')
  assert isinstance(text,str) and quality in ('HIGH','MEDIUM','LOW') and basis in ('DIRECT_PROSE','LABELLED_DIAGRAM','DISPLAYED_EQUATION')
  if not text.strip() or quality!='HIGH' or literal['confidence']!='HIGH' or page['view_status']!='COMPLETE' or page['PDF_page']<25 or page['PDF_page']>30:ready=False
  result.append({'instruction':key,'PDF_page':page['PDF_page'],'literal_index':at,'value':item['value'],'confidence':literal['confidence'],'rule_summary':text,'relation_confidence':quality,'basis':basis})
 return ('FOUR_METHOD_RECORDS_LOCATED' if ready and len(result)==4 else 'METHOD_RECORDS_PARTIAL_OR_UNKNOWN'),result
