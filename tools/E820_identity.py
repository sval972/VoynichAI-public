"""Legacy adapter name; source place-definition records, not author identity."""
def identity(observations,decision):
    fields=decision['position_fields'];assert type(fields)==dict and set(fields)=={'A','E','I','O','u'}
    anchors=[];complete=True
    for k in ['A','E','I','O','u']:
        f=fields[k]
        if f is None:complete=False;continue
        assert type(f)==dict and type(f.get('PDF_page'))==int and type(f.get('literal_index'))==int
        found=[o for o in observations if o['PDF_page']==f['PDF_page']];assert len(found)==1
        o=found[0];j=f['literal_index'];assert 0<=j<len(o['visible_literals'])
        t=o['visible_literals'][j];assert t['role']=='PLACE_'+k and type(t['text'])==str and t['text'] and t['text']==f['value']
        assert type(f.get('position_description'))==str and f.get('relation_confidence') in ['HIGH','MEDIUM','LOW'] and f.get('basis') in ['DIRECT_PROSE','LABELLED_DIAGRAM']
        complete=complete and bool(f['position_description'].strip()) and f['relation_confidence']=='HIGH' and t['confidence']=='HIGH' and o['view_status']=='COMPLETE' and 9<=o['PDF_page']<=20
        anchors.append(dict(place=k,PDF_page=o['PDF_page'],literal_index=j,value=f['value'],confidence=t['confidence'],position_description=f['position_description'],relation_confidence=f['relation_confidence'],basis=f['basis']))
    return ('FIVE_PLACE_RECORDS_LOCATED' if complete and len(anchors)==5 else 'PLACES_PARTIAL_OR_UNKNOWN'),anchors
