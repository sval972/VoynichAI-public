"""Single-opening-leaf literal anchors; no historical person expansion."""
def identity(observations,decision):
    fs=decision['identity_fields'];assert isinstance(fs,dict) and sorted(fs)==['author','date','title']
    rows=[];good=True
    for name,tag in zip(('title','author','date'),('WORK_TITLE','AUTHOR','DATE')):
        item=fs[name]
        if item is None:good=False;continue
        assert isinstance(item,dict) and type(item.get('PDF_page'))==int and type(item.get('literal_index'))==int
        matching=list(filter(lambda o:o['PDF_page']==item['PDF_page'],observations));assert len(matching)==1
        at=item['literal_index'];values=matching[0]['visible_literals'];assert at>=0 and at<len(values)
        v=values[at];assert v['role']==tag and isinstance(v['text'],str) and len(v['text'])>0 and v['text']==item['value']
        if v['confidence']!='HIGH':good=False
        rows.append({'field':name,'PDF_page':item['PDF_page'],'literal_index':at,'value':item['value'],'confidence':v['confidence']})
    if len(rows)!=3:good=False
    else:
        leaf=rows[0]['PDF_page']
        if leaf<1 or leaf>8 or any(r['PDF_page']!=leaf for r in rows):good=False
    return ('PRINTED_IDENTITY_SUPPORTED' if good else 'PARTIAL_OR_UNKNOWN'),rows
