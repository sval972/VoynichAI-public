"""Independent six-record metadata gate; no producer imports or ink truth."""
def identity(observations,decision):
 keys=['A','R','M','S','ARE','ARME'];values=decision['source_records'];assert isinstance(values,dict) and sorted(values)==sorted(keys)
 out=[];complete=True
 for key in keys:
  f=values[key]
  if f is None:complete=False;continue
  assert isinstance(f,dict) and type(f.get('PDF_page')) is int and type(f.get('literal_index')) is int
  match=list(filter(lambda o:o['PDF_page']==f['PDF_page'],observations));assert len(match)==1
  page=match[0];index=f['literal_index'];assert index>=0 and index<len(page['visible_literals']);literal=page['visible_literals'][index]
  isword=key in ['ARE','ARME'];role=('RECORD_WORD_' if isword else 'RECORD_FORM_')+key;allowed=[key.lower()] if isword else [key,key.lower()]
  assert literal['role']==role and literal['text']==f['value'] and literal['text'] in allowed
  text=f.get('description');confidence=f.get('relation_confidence');basis=f.get('basis');assert isinstance(text,str) and confidence in ('HIGH','MEDIUM','LOW') and basis==('PRINTED_EXAMPLE_GROUP' if isword else 'PRINTED_ALPHABET_ROW')
  if page['PDF_page']!=(31 if isword else 16) or page['view_status']!='COMPLETE' or literal['confidence']!='HIGH' or confidence!='HIGH' or not text.strip():complete=False
  out.append({'record':key,'PDF_page':page['PDF_page'],'literal_index':index,'value':f['value'],'confidence':literal['confidence'],'description':text,'relation_confidence':confidence,'basis':basis})
 return ('FOUR_FORMS_TWO_PREFIX_ASSOCIATIONS_LOCATED' if complete and len(out)==6 else 'FORMS_OR_PREFIX_LINKS_PARTIAL_OR_UNKNOWN'),out
