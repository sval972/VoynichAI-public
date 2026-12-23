"""Independent five-place literal/relation record gate; one historical observer."""
def identity(obs,d):
    fs=d['position_fields'];assert isinstance(fs,dict) and sorted(fs)==['A','E','I','O','u']
    result=[];ready=True
    for key in ('A','E','I','O','u'):
        x=fs[key]
        if x is None:ready=False;continue
        assert isinstance(x,dict) and type(x.get('PDF_page')) is int and type(x.get('literal_index')) is int
        pages=list(filter(lambda z:z['PDF_page']==x['PDF_page'],obs));assert len(pages)==1
        page=pages[0];at=x['literal_index'];v=page['visible_literals'];assert at>=0 and at<len(v)
        literal=v[at];assert literal['role']=='PLACE_'+key and isinstance(literal['text'],str) and len(literal['text'])>0 and literal['text']==x['value']
        text=x.get('position_description');confidence=x.get('relation_confidence');basis=x.get('basis')
        assert isinstance(text,str) and confidence in ('HIGH','MEDIUM','LOW') and basis in ('DIRECT_PROSE','LABELLED_DIAGRAM')
        if len(text.strip())==0 or confidence!='HIGH' or literal['confidence']!='HIGH' or page['view_status']!='COMPLETE' or page['PDF_page']<9 or page['PDF_page']>20:ready=False
        result.append({'place':key,'PDF_page':page['PDF_page'],'literal_index':at,'value':x['value'],'confidence':literal['confidence'],'position_description':text,'relation_confidence':confidence,'basis':basis})
    return ('FIVE_PLACE_RECORDS_LOCATED' if ready and len(result)==5 else 'PLACES_PARTIAL_OR_UNKNOWN'),result
