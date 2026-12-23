"""Legacy pipeline adapter name; checks four rule locators, not author identity."""
def identity(observations,decision):
    fs=decision['rule_fields'];assert type(fs)==dict and set(fs)=={'1','2','3','4'}
    anchors=[];complete=True
    for n in ['1','2','3','4']:
        f=fs[n]
        if f is None:complete=False;continue
        assert type(f)==dict and type(f.get('PDF_page'))==int and type(f.get('literal_index'))==int
        matches=[o for o in observations if o['PDF_page']==f['PDF_page']];assert len(matches)==1
        o=matches[0];j=f['literal_index'];assert 0<=j<len(o['visible_literals'])
        t=o['visible_literals'][j];assert t['role']=='RULE_'+n and type(t['text'])==str and t['text'] and t['text']==f['value']
        complete=complete and t['confidence']=='HIGH' and o['view_status']=='COMPLETE' and 89<=o['PDF_page']<=97
        anchors.append(dict(rule_number=int(n),PDF_page=o['PDF_page'],literal_index=j,value=f['value'],confidence=t['confidence']))
    return ('FOUR_PRECEDING_RULES_LOCATED' if complete and len(anchors)==4 else 'PRECEDING_RULES_PARTIAL_OR_UNKNOWN'),anchors
