def identity(observations,decision):
    fields=decision['identity_fields'];assert type(fields) is dict and set(fields)=={'title','author','date'}
    anchors=[];complete=True
    for field,role in [('title','WORK_TITLE'),('author','AUTHOR'),('date','DATE')]:
        f=fields[field]
        if f is None:complete=False;continue
        assert type(f) is dict and type(f.get('PDF_page')) is int and type(f.get('literal_index')) is int
        pages=[o for o in observations if o['PDF_page']==f['PDF_page']];assert len(pages)==1
        literals=pages[0]['visible_literals'];j=f['literal_index'];assert 0<=j<len(literals)
        v=literals[j];assert v['role']==role and type(v['text']) is str and bool(v['text']) and f['value']==v['text']
        complete=complete and v['confidence']=='HIGH'
        anchors.append(dict(field=field,PDF_page=f['PDF_page'],literal_index=j,value=f['value'],confidence=v['confidence']))
    complete=complete and len(anchors)==3 and len({a['PDF_page'] for a in anchors})==1 and all(1<=a['PDF_page']<=8 for a in anchors)
    return ('PRINTED_IDENTITY_SUPPORTED' if complete else 'PARTIAL_OR_UNKNOWN'),anchors
