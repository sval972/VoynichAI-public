"""Separate literal/shape-record checker; no producer import."""
def forms(observations,decision):
 values=decision['form_fields'];assert isinstance(values,dict) and sorted(values)==['A','M','R','S']
 result=[];complete=True
 for k in ('A','R','M','S'):
  f=values[k]
  if f is None:complete=False;continue
  assert isinstance(f,dict) and type(f.get('PDF_page')) is int and type(f.get('transcription_index')) is int
  match=list(filter(lambda o:o['PDF_page']==f['PDF_page'],observations));assert len(match)==1
  page=match[0];at=f['transcription_index'];assert at>=0 and at<len(page['transcriptions']);literal=page['transcriptions'][at]
  assert literal['subject']=='LETTER_ROW_'+k and f['value']==literal['text'] and literal['text'] in (k,k.lower())
  text=f.get('shape_description');quality=f.get('shape_confidence');basis=f.get('basis')
  assert isinstance(text,str) and quality in ('HIGH','MEDIUM','LOW') and basis=='PRINTED_ALPHABET_ROW'
  if page['PDF_page']!=16 or page['view_status']!='COMPLETE' or literal['confidence']!='HIGH' or quality!='HIGH' or not text.strip():complete=False
  result.append({'role':k,'PDF_page':page['PDF_page'],'transcription_index':at,'value':literal['text'],'confidence':literal['confidence'],'shape_description':text,'shape_confidence':quality,'basis':basis})
 return ('FOUR_PRINTED_FORMS_RECORDED' if complete and len(result)==4 else 'FORMS_PARTIAL_OR_UNKNOWN'),result
