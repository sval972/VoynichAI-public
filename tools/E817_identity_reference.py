"""Independent numbered-literal inventory records; no semantic completeness claim."""
def identity(obs,d):
    fields=d['rule_fields'];assert isinstance(fields,dict) and sorted(fields)==['1','2','3','4']
    rows=[];good=True
    for k in range(1,5):
        x=fields[str(k)]
        if x is None:good=False;continue
        assert isinstance(x,dict) and type(x.get('PDF_page')) is int and type(x.get('literal_index')) is int
        matching=list(filter(lambda z:z['PDF_page']==x['PDF_page'],obs));assert len(matching)==1
        page=matching[0];at=x['literal_index'];values=page['visible_literals'];assert at>=0 and at<len(values)
        literal=values[at];assert literal['role']=='RULE_%d'%k and isinstance(literal['text'],str) and len(literal['text'])>0 and literal['text']==x['value']
        if literal['confidence']!='HIGH' or page['view_status']!='COMPLETE' or not 89<=page['PDF_page']<=97:good=False
        rows.append(dict(rule_number=k,PDF_page=page['PDF_page'],literal_index=at,value=x['value'],confidence=literal['confidence']))
    return ('FOUR_PRECEDING_RULES_LOCATED' if good and len(rows)==4 else 'PRECEDING_RULES_PARTIAL_OR_UNKNOWN'),rows
