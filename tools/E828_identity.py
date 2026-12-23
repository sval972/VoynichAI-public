"""Legacy adapter name: six single-observer form/association records."""
KEYS=('A','R','M','S','ARE','ARME')
def identity(obs,d):
 fs=d['source_records'];assert type(fs)==dict and set(fs)==set(KEYS)
 ready=True;anchors=[]
 for key in KEYS:
  x=fs[key]
  if x is None:ready=False;continue
  assert type(x)==dict and type(x.get('PDF_page'))==int and type(x.get('literal_index'))==int
  pages=[o for o in obs if o['PDF_page']==x['PDF_page']];assert len(pages)==1
  o=pages[0];i=x['literal_index'];assert 0<=i<len(o['visible_literals']);v=o['visible_literals'][i]
  form=key in KEYS[:4];role=('RECORD_FORM_' if form else 'RECORD_WORD_')+key
  allowed=[key,key.lower()] if form else [key.lower()]
  assert v['role']==role and v['text']==x['value'] and v['text'] in allowed
  assert type(x.get('description'))==str and x.get('relation_confidence') in ['HIGH','MEDIUM','LOW'] and x.get('basis')==('PRINTED_ALPHABET_ROW' if form else 'PRINTED_EXAMPLE_GROUP')
  ready=ready and o['PDF_page']==(16 if form else 31) and o['view_status']=='COMPLETE' and v['confidence']=='HIGH' and x['relation_confidence']=='HIGH' and bool(x['description'].strip())
  anchors.append(dict(record=key,PDF_page=x['PDF_page'],literal_index=i,value=x['value'],confidence=v['confidence'],description=x['description'],relation_confidence=x['relation_confidence'],basis=x['basis']))
 return ('FOUR_FORMS_TWO_PREFIX_ASSOCIATIONS_LOCATED' if ready and len(anchors)==6 else 'FORMS_OR_PREFIX_LINKS_PARTIAL_OR_UNKNOWN'),anchors
