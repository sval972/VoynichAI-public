"""Single-observer printed-form record gate; not physical ownership truth."""
def forms(obs,d):
 fs=d['form_fields'];assert type(fs)==dict and set(fs)=={'A','R','M','S'}
 ready=True;anchors=[]
 for key in ['A','R','M','S']:
  x=fs[key]
  if x is None:ready=False;continue
  assert type(x)==dict and type(x.get('PDF_page'))==int and type(x.get('transcription_index'))==int
  pages=[o for o in obs if o['PDF_page']==x['PDF_page']];assert len(pages)==1
  o=pages[0];i=x['transcription_index'];assert 0<=i<len(o['transcriptions']);v=o['transcriptions'][i]
  assert v['subject']=='LETTER_ROW_'+key and v['text']==x['value'] and v['text'] in [key,key.lower()]
  assert type(x.get('shape_description'))==str and x.get('shape_confidence') in ['HIGH','MEDIUM','LOW'] and x.get('basis')=='PRINTED_ALPHABET_ROW'
  ready=ready and x['PDF_page']==16 and o['view_status']=='COMPLETE' and v['confidence']=='HIGH' and x['shape_confidence']=='HIGH' and bool(x['shape_description'].strip())
  anchors.append(dict(role=key,PDF_page=x['PDF_page'],transcription_index=i,value=x['value'],confidence=v['confidence'],shape_description=x['shape_description'],shape_confidence=x['shape_confidence'],basis=x['basis']))
 return ('FOUR_PRINTED_FORMS_RECORDED' if ready and len(anchors)==4 else 'FORMS_PARTIAL_OR_UNKNOWN'),anchors
